# Operator pause / reset channel — observed file contract (proposal note)

> Status: **proposal note only**, 2026-12-06. No IDL, schema, profile, manifest,
> contract hash or lock file is changed. It records an in-service **session-level
> operator channel** read from a colleague's LeRobot fork, because the semantics
> differ from both `StopRequest` and the lease, and a future capability-plane
> design must not conflate them.
> Author: ZCode, for J. Cheng. Reviewer: pending.

## 1. What this is

`jcheng-interfaces` already distinguishes a **stop request** from safety evidence
([`stop-confirmation-levels.md`](stop-confirmation-levels.md)) and asks for a
lease **holder identity** on the mobile side
([`base-intent-and-lease-holder.md`](base-intent-and-lease-holder.md)). This note
records a third thing: an operator **pause** that stops *producing and recording*
while leaving the robot under a position hold, plus a **reset** that moves it back
to the episode-start pose. Neither surface exists in our contract.

Source: `ums-piper@192.168.5.19`, `~/PycharmProjects/lerobot`
(HEAD `45a0756d`, upstream LeRobot 0.7.1) with two uncommitted changes:
`src/lerobot/rollout/pause.py` (new, 386 lines) and 11 added lines in
`src/lerobot/rollout/strategies/base.py`. Snapshot:
`3P1_renew/phase1-piperx-absorb/ums-piper/PycharmProjects/lerobot/`
(SHA-256 `manifest/ums-piper-lerobot-patch.sha256`).

## 2. Observed contract (A for "code says this")

| Topic | Observed behaviour |
|---|---|
| Activation | **opt-in**: nothing happens unless `PIPER_PAUSE_CMD` names a JSON file; reset needs `PIPER_RESET_CMD` |
| Pause command | `{"paused": bool, "seq": int, "ts": float}`, written atomically (`tmp` + `os.replace`); `seq` defaults to previous + 1 |
| Polling | control loop polls once per tick, keyed by **mtime**; an unchanged file is not re-applied |
| Effect of pause | dispatch is denied and the ordinary send path applies the **local position hold**; the inference engine is inactive, so no actions are produced and **no data is recorded** |
| Policy veto | the policy may expose `can_pause()`; a false return refuses the pause (message: 当前关键段未结束，请先按成功/失败) |
| Pause status | `{"paused", "ts", "state", "error", "record"}` to `PIPER_PAUSE_STATUS` (default: next to the command file), plus a ~1 s heartbeat so a console can tell "paused" from "crashed" |
| Reset command | `{"seq", "ts"}` to `PIPER_RESET_CMD`; **honoured only while paused** (otherwise rejected: 先暂停/换局再复位) |
| Reset action | calls `reset_cb` → `return_to_initial_position(ctx.hardware)`: a **blocking ≈3 s interpolated move** back to the pose captured at connect time |
| Reset status | `{"state": "idle|resetting|done|failed|rejected", "ts", "error", "record"}` to `PIPER_RESET_STATUS` |
| After reset | a completed reset **never resumes** the session; the operator resumes explicitly |
| On exit | the controller publishes a final non-paused status |
| Hook point | `BaseStrategy` control loop: `pause.poll(ctx)` after each `_tick()`, `pause.close()` in `finally` |

## 3. Why it is not a stop

| Surface | Denies dispatch | Moves the robot | Records data | Authority |
|---|---|---|---|---|
| `StopRequest` / `StopResponse` | yes | no (holds) | no | gateway + lease |
| **Operator pause** | yes | no (hold) | **no** | local session, file IPC |
| **Operator reset** | while paused | **yes, ≈3 s move** | no | local session, file IPC |
| `ExecuteMotion` | n/a | yes | n/a | lease + safety envelope |

Two consequences:

1. **Pause is a session concept, not a safety concept.** It is closer to "stop
   consuming the action chunk and stop writing episodes" than to a stop latch.
   Treating it as `StopResponse.accepted` would repeat the exact confusion
   `stop-confirmation-levels.md` was written to prevent.
2. **Reset is motion.** It moves both arms to a stored pose with no lease, no
   safety state and no cancellation path other than killing the process. In our
   layering that is an `ExecuteMotion`-class action and cannot be adopted as a
   bare local callback.

## 4. Gaps if this were promoted to a contract

| Gap | Detail |
|---|---|
| Transport | a JSON file polled by mtime: no authentication, no client identity, no acknowledgement beyond `seq` echo |
| Liveness | "paused" vs "crashed" is inferred from a 1 s heartbeat file, not from a control-plane connection |
| Authority | a single operator is assumed; nothing arbitrates two consoles writing the same command file |
| Veto ownership | `can_pause()` is a **policy** hook; a policy can therefore refuse a pause. Whether the operator or the policy owns that decision is a safety question, not an adapter one |
| Reset safety | no speed/profile limit is stated in the interface, no pre-conditions on pose occupancy, no post-condition that the arm actually reached the pose |
| Resume | `seq` monotonicity is the only guard against replaying a stale command |

## 5. Decision requested

1. Whether the ecosystem wants an **operator pause** concept at all, and if so at
   which layer: session/recorder (learning side) or capability plane (`system`).
2. If a reset belongs to the capability plane, it should be expressed as an
   `ExecuteMotion` goal with a stored target pose, an operator id, and the usual
   safety envelope — not as a callback.
3. Whether the pause/resume decision may be vetoed by the policy. Recommend
   **no**: a refusal channel owned by the model is a new failure mode.

## 6. Read scope

- **Read**: `rollout/pause.py` in full (docstring, constants, state machine,
  status writer), the 11-line integration in `strategies/base.py`, and
  `local_changes.patch`.
- **Not read**: the rest of the LeRobot fork, the policy classes implementing
  `can_pause`, the console that writes the command files.
- **Not executed**: no rollout, no pause/resume, no reset. Nothing was moved.
