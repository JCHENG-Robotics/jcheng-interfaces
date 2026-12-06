# Single-arm PiPER X adapter on Thor — observed contract (proposal note)

> Status: **proposal note only**, 2026-12-06. No IDL, schema, profile, contract
> hash or lock file is changed. It records what the in-service single-arm stack
> actually does, read on the unit on 2026-12-05/06, and **corrects three facts**
> in [`piper-dual-bimanual-adapter.md`](piper-dual-bimanual-adapter.md) without
> rewriting that note. Any future single-arm profile is a contract change and
> needs [`VERSIONING.md`](../VERSIONING.md) and [`CONTRACT.md`](../CONTRACT.md).
> Author: ZCode, for J. Cheng. Reviewer: pending.

## 1. What is being proposed

`piper-dual-bimanual-adapter.md` (2026-12-03) recorded the **14-value dual-arm**
adapter from the 5090 working copy. The in-service unit (`JCR-EDGE-002`, host
`ums-piper`) has since been reduced to **one arm**, and the capture/inference
stack now runs a **7-value** observation and action vector with two cameras.
This note records that shape so a future single-arm profile does not have to
rediscover it, and flags where the 2026-12-03 note no longer matches the field.

## 2. Observed single-arm contract (source read, A for "code says this")

Source: `ums-piper:~/lerobot_piper_local` (HEAD `2663938`, 7 modified + 8
untracked files at read time), `~/run_piper_rollout.sh` (364 lines),
`~/piper_config.json`, `~/piper_RLtoken/{README.md,piper_rlt}`,
`~/PycharmProjects/DAgger/docs/integrate_agilex.md`.
Snapshot: `3P1_renew/phase1-piperx-absorb/ums-piper/` (SHA-256 manifests
`ums-piper-code.sha256`, `ums-piper-docs.sha256`).

| Topic | Observed behaviour |
|---|---|
| Vector width | **7 values**: `joint1.pos` … `joint6.pos` + `gripper.pos`; profile name `single7_2view_sync` |
| Units | joints normalized **−100…100**, gripper a **0…100 opening reading** — same convention as the 14-value form, not degrees/metres |
| Action | absolute position targets on the same `.pos` keys; returned dict is the post-processed target, not a sensor reading |
| Cameras | **2**: wrist `CV2C86100192` (Gemini 305) + top `CP2C863001B6` (335L), 640×480 @ 30 fps MJPG, resolved by USB serial |
| Images | `PIPER_IMAGE_UNIT=float` makes the plugin return `float32 [0,1]`; consumers must not divide by 255 again |
| Rate limiting | `speed_pct=50`, `mode_ctrl_every_n=0`, `max_relative_target=4.0`, `slew_limit=6.0` (same triad/values as the dual form) |
| Inference queue | `--inference.queue_threshold=45` |
| Recording default | `piper_record.py --speed-pct` defaults to **100**, i.e. recording runs at full speed while inference runs at 50 % |
| CAN identity | interface names are bound to **adapter serial numbers** by `/etc/udev/rules.d/99-piper-can.rules`; `~/piper_config.json` maps `slot` → `can_name` / `original_iface` / `bus_info` (e.g. `1-4.2.3:1.0`) / `role` / `firmware` |
| Firmware | all four configured arms report `S-V1.9-1` |
| Torque on disconnect | `disable_torque_on_disconnect=True` is the configured default; the log warns that a prior hold command does not guarantee pose retention |

## 3. Corrections to the 2026-12-03 note

1. **Gripper normalisation — the per-arm idea was reverted.** `lerobot_piper_local`
   history shows `a549d57` normalising the gripper by each arm's own travel
   (leader 103.3 mm / follower 67.5 mm), then `2663938` declaring that a
   misjudgement and **reverting to the unified 99500**. Any adapter that derives
   a per-arm gripper span from this stack contradicts the current field state.
2. **Camera count and serials.** The dual note lists three cameras
   (`CV2F861000LH` left wrist, `CV2C86100192` right wrist, `CP2C863001B6` top).
   The unit now runs **two**: `CV2C86100192` wrist + `CP2C863001B6` top. The
   `CV2F861000LH` unit is no longer in service; hard-coding either the old
   three-camera shape or the serials is equally wrong.
3. **Rate-limit values are now verified on hardware operation**, not only read
   from a configuration file: the 50 % / `mode_ctrl_every_n=0` / 4.0 / 6.0 set
   is what the live rollout script passes per arm, and `queue_threshold=45` is
   the deployed inference-side value.

## 4. Policy-layer facts this adapter must survive

Both observed policy paths impose a requirement on the inference backend, which
is a contract-relevant fact for any policy adapter surface:

| Path | Requirement |
|---|---|
| RL-token (`piper_rlt`) | `RLTPolicy → PolicyServer → AdapterBackend → FlashRTPi05 → piper_follower_fb`; VLA predicts 50 steps, the RL stage executes/records the first **10** (sync 50/10); `z_rl` is 1024-dim; FP8 `server.infer` ≈ 82 ms inside a 30 Hz budget |
| FlowDAgger (`flowdagger-piper`) | the steering net is trained on the **unconditional** sampler, so deployment must use `--inference.type=sync`; RTC changes the noise→action map and invalidates it. Injection is at the policy classmethod (`flowdagger.cli_hook`), and `FLOWDAGGER_CKPT` empty must reproduce the baseline command exactly |

## 5. Why this is still not a profile

1. **The 7-value vector is adapter-local.** Joint values in −100…100 and a 0…100
   gripper reading are LeRobot conventions; the registered profile is a 6-DoF arm
   in degrees with an unverified zero/sign. Encoding the normalized form would
   fabricate hardware semantics.
2. **The 2-camera set is a task choice, not a device fact.** `wrist` + `top`
   reflects the current task, not the sensor inventory; a profile must not freeze
   a camera list that changes with the experiment.
3. **Hold/disconnect semantics still differ per control path** (position vs
   impedance) and the current default disables torque on disconnect. Neither is
   settled enough to become a safety field.

## 6. What must be settled before schema work

- Whether the ecosystem wants a **single-arm 7-D capture profile** at all, or
  keeps this shape entirely inside the learning side.
- The gripper reading's metric mapping (0…100 count → mm), given the 99500
  unified calibration.
- Whether `queue_threshold` and the slew triad belong to an adapter contract or
  remain runtime configuration.

## 7. Read scope

- **Read**: `lerobot_piper_local` README/USAGE and git state, `run_piper_rollout.sh`
  parameter block, `piper_config.json`, `piper_RLtoken/README.md` and
  `piper_rlt` layout, `DAgger/docs/integrate_agilex.md`, `runs/task1_s25/*.json`,
  CAN/video device state.
- **Not read**: `piper_rlt` module bodies, `lerobot_piper_local` module bodies,
  cache files, weight tensors, DAgger frame data.
- **Not executed**: any training, inference, rollout or motion on the unit.
