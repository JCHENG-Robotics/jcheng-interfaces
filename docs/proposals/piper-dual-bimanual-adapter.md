# Dual-PiPER bimanual adapter — observed upstream contract (proposal note)

> Status: **proposal note only**, 2026-12-03. No IDL, schema, profile, contract
> hash or lock file is changed. Nothing here was measured on a unit; it records
> what a colleague's LeRobot adapter (read on 2026-12-03, in-service on a Thor
> deployment) actually does, so that a future dual-arm profile does not have to
> rediscover it. A dual-arm profile is a contract change and needs
> [`VERSIONING.md`](../VERSIONING.md) and [`CONTRACT.md`](../CONTRACT.md).
> Author: ZCode, for J. Cheng. Reviewer: pending.

## 1. What is being proposed

PiPER X is registered as a single 6-DoF CAN arm (`agilex.piper-x`). The colleague
stack runs **two** of them through one LeRobot follower class, with a 14-value
observation and action vector. If the ecosystem ever admits a dual-arm PiPER X
platform (`JCR-MMR-*`), the adapter-facing facts below decide whether a single
`robot-profile` can describe it. This note records them, grades them, and lists
what must be settled before any schema work.

## 2. Observed adapter contract (source read, A for "code says this")

Source: `ums-5090:~/wyt/refs/thor_drivers/{lerobot_robot_piper,lerobot_piper_local}`
plus `piper_RLtoken/rl/runtime.py`, and a line-numbered interface summary at
`~/wyt/piper_kit/dsrl_real/docs/piper_interface.md` (snapshot:
`3P1_renew/phase1-piperx-absorb/5090/wyt/`).

| Topic | Observed behaviour |
|---|---|
| Registration | `BiPiperFollowerConfig`, name `bi_piper_follower`; the plugin registers itself through a `.pth` import |
| Observation | 14 float keys, `left_joint1.pos` … `left_gripper.pos`, then `right_*` in the same order |
| Units | **joints are normalized −100…100; the gripper is a 0…100 opening reading** — not degrees and not metres |
| Action | the same `.pos` keys, **absolute position targets**; the returned dict is the post-processed target, **not a sensor reading** |
| Three-way distinction | policy target, actually dispatched target and observed position must be kept apart by any adapter |
| Rate limiting | both arms at 50 % speed, `mode_ctrl_every_n=0`, `max_relative_target=4.0`, `slew_limit=6.0`, `smoothing_alpha=0.4` |
| Smoothing order | with a slew limit set, the last **dispatched** target is the base: smooth first, then clamp the joint increment; the gripper bypasses this layer |
| Hold | plain position mode holds the last target; there is no separate hold command at the dual-arm layer; a stop must preserve the last gripper command (never open or home) |
| Disconnect | `disconnect()` calls the single-arm default `disable_torque=False`: cameras close first, then the bus, **no active unload**; the pyAgxArm impedance path behaves differently and locks posture with `hold_position` (`move_j`) first — the field must confirm the actual control mode |
| Cameras | resolved by USB serial (`CV2F861000LH` left wrist, `CV2C86100192` right wrist, `CP2C863001B6` top), smallest YUYV colour node, frame read to verify, then MJPG; **never hard-code `/dev/videoN`** |
| Images | 480×640×3 at 30 fps MJPG; with `PIPER_IMAGE_UNIT=float` the plugin already returns `float32 [0,1]` — do not divide by 255 again |

## 3. Why this is not a profile yet

1. **Units are adapter-local.** A normalized −100…100 joint reading is a LeRobot
   convention, not a PiPER X fact; the registered profile is in degrees with
   rad/s velocities and an unverified zero/sign. Encoding the normalized form in
   a profile would fabricate hardware semantics.
2. **The gripper reading is uncalibrated** (0…100 opening). The device profile's
   gripper is a prismatic joint in metres with `mimic` fingers; the mapping
   between the two is unmeasured on hardware.
3. **Hold/disconnect differ per control path** (position vs impedance). A profile
   that claims one behaviour would be wrong on the other path.
4. **Left/right labels are inverted in the paired dataset.** The colleague's
   π₀.₅ corpus labels `left_*` on indices 0…6 while the physically active arm is
   the right one (`std ≈ 0` on 7…13). Any dual-arm profile must map by index, not
   by literal left/right — see
   [`piper-x-rlt.md`](../../../jcheng-research/references/manipulation/piper-x-rlt.md) §5.

## 4. What would have to be settled first

| Question | Why it blocks a profile |
|---|---|
| Is the dual-arm pair one platform (`JCR-MMR`) or two `JCR-ARM` devices plus a binding? | decides the registry shape, not just a doc |
| Which control mode is authoritative at the field site — position or impedance? | decides hold/disconnect semantics |
| Are the two arms' zero offsets and signs measured per unit? | the single-arm profile already flags J4/J5 sign changes across firmware S-V1.8-8/-9 |
| Does the gripper have a measured open/closed stroke in metres? | the 0…100 reading cannot be inverted without it |
| Is the 4.0 / 6.0 / 0.4 safety triad derived from a measurement or copied between stacks? | an unverified triad must not become a limit |

## 5. Verification status

- **Read**: the adapter sources and the line-numbered summary. Nothing executed,
  no bus opened, no robot moved.
- **Not verified**: every number above as hardware behaviour; the units of the
  gripper reading; the effect of `disable_torque=False` on an unpowered arm.
- **Grading**: "the code does this" is A; "the hardware behaves this way" stays
  unverified, exactly like `agilex.piper-x`'s `verification: unverified`.
