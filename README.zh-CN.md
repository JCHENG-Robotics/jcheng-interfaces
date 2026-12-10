# jcheng-interfaces

**简体中文** | [English](README.md)

JCHENG Robotics 的统一接口契约仓库。

> 状态：**实验性** — 截至 2026-12-10，技能消费契约 v1 已获接受，[v0.9.0](https://github.com/JCHENG-Robotics/jcheng-interfaces/tree/v0.9.0) 已打附注标签（`0dc7f73`）；v0.8.0 已打附注标签（`v0.8.0` →
> `a88d261`，2026-12-02）；`v0.7.0` 打标签于 `63e21a0`。截至 2026-12-10，`jcheng-system`、`jcheng-studio`、`jcheng-applications`、`jcheng-teleop` 和 `jcheng-skills` 均固定 `>=0.9,<0.10` 与 v0.9.0 哈希；`jcheng-learning` 保持 v0.5.0，`jcheng-mobile` 保持 v0.8.0，声明型仓库保持 v0.3.0。契约审计已签字；
> 契约测试通过 CI；签名标签 `v0.2.0` 已通过 GitHub 验证。2026-12-03 将
> `pyproject.toml` 的版本从 `0.2.0` 对齐到 `0.8.0`，`VERSION`、
> `pyproject.toml`、`interface_manifest.json` 与 CHANGELOG 四个版本源现已一致，
> 未改动 IDL、schema 或契约哈希；v0.3.0（附注标签，2026-11-28）增加多链契约与
> robot-profile v2；v0.4.0 增加 `intent_source` 能力类；v0.5.0 在 skill-intent
> 提案（PR #25）之后增加 `SkillIntent` 能力面消息（PR #26），并在 `ffc2272`
> 打标签；v0.6.0 增加 `robot-profile.v2` 的 `ethernet_arm` kind，用于厂商以太网
> 实时臂（ROKAE xCore AR5），既不是 CAN 也不是 EtherCAT；v0.7.0 增加
> `MotionCommand.kind: SERVO`（有界单 tick 关节 setpoint，不是原始舵机/寄存器
> 命令），复用 `pose` profile，并增加可选的 `ethernet_arm` `backend`
> 控制模式/阻抗块；v0.8.0 增加租约/安全代次与分类停止类型（R4 C1/C2）。
> v0.4.0 在打标签前已被取代。2026-12-05 起契约 CI 迁移到
> Jazzy/Ubuntu 24.04 + Python 3.12，Humble 镜像退役；契约哈希不变。
> 不包含节点、硬件访问或厂商依赖。
> 本文为英文主文档的中文对照；如有歧义，以英文版为准。

## 1. 职责

- 一个 ROS 2 包 `jcheng_interfaces`：15 msg / 10 srv / 1 action。
- JSON Schema、OpenAPI `/v1`、WebSocket `/v1` 与错误码注册表。
- 纯 Python 契约绑定 `jcheng_contracts`。
- 契约哈希 `contract_hash` 与 `interface_manifest.json`。
- 兼容性检查与契约文档。

**不包含：** 节点、硬件访问、厂商依赖、业务逻辑。

## 2. 为什么先审计

现有基线已经有一套分散的接口：

- `arm_interfaces/action/ArmMove.action`、`srv/ValidateTrajectory.srv`。
- Studio 后端 `/api/*`（预览、执行、停止、租约、事件）。
- 网关 `/motion/*`、`/chassis/*`、`/state`、`/safety_stop`。
- `armpi_safety` 的 `ValidateTrajectory` 与 `/safety_stop` 消费语义。

如果直接定义新契约，容易重复命名、改变单位/坐标系、破坏兼容性或丢失安全语义。
因此 M1/M2 的门禁是：**先审计，后定版**。

- [契约审计计划](docs/CONTRACT_AUDIT_PLAN.md)
- [契约审计（M2.1，已签字）](docs/CONTRACT_AUDIT.md)
- [M1 范围](docs/M1-SCOPE.md)
- [M2 范围](docs/M2-SCOPE.md)
- [契约原则（v0.1）](docs/CONTRACT.md)
- [版本策略](docs/VERSIONING.md)
- [兼容性矩阵](docs/COMPATIBILITY.md)

## 3. v0.8 目录

```text
ros2_ws/src/jcheng_interfaces/    # 15 msg / 10 srv / 1 action
schemas/                          # JSON Schema / OpenAPI / WS / error codes
python/jcheng_contracts/          # Python 绑定与 manifest 工具
tests/                            # 契约/兼容性/parity 测试
tools/                            # manifest / schema / 硬件原语检查
interface_manifest.json           # 逐文件哈希 + 契约哈希
```

v0.2 是 additive 停止确认发布：`StopResponse` 增加 `confirmation`
（`request_accepted` / `backend_confirmed`）、`physical_stop=unverified` 和
可选的 `requested_at`。v0.3.0 增加 `robot-profile.v2`（与总线无关的 n-DoF
配置，含逐链 workspace/tip、`kind` 与带类型的夹爪）、`MotionCommand`、
`TeleopCommand`、`ControlLease` 上的 `chain_id`（空 = 默认链）、
`RobotState.chain_ids`，以及由 profile 驱动的 `GripperCommand.unit`，
移除固定的 2.22 rad 上限。v0.4.0 只修改
`schemas/capability-manifest.v1.schema.json`：`intent_source` 加入
`safety.class` 枚举，不授予运动权限；系统租约、deadman、限位与停止锁存
仍然决定控制。v0.5.0 增加 `SkillIntent.msg`（有界 50 步绝对关节 + 夹爪提案，
带模型/profile 哈希、观测来源、`seq` 与 deadman 字段；不携带租约，不是运动
权限，也不是轨迹命令）。v0.6.0 增加 `ethernet_arm` kind（要求
`joints[].index`，与 `can_arm` / `ethercat_arm` 相同的跨字段规则）。v0.7.0
增加 `MotionCommand.kind: SERVO`（复用 `pose` profile，不新增字段），以及
`ethernet_arm` 的可选 `chains[].backend`（`joint_position` /
`joint_impedance` 控制模式与 7 关节阻抗块）；backend 是已调试硬件的现场事实，
不是运动授权，租约、实测起始状态、限位与 `confirmed` 门禁仍然决定。v0.8.0
增加 `ControlLease.generation`（`uint64`，可选，0 = 未启用）和
`SafetyState.safety_generation` / `SafetyState.stop_kind`（`NONE` / `HOLD` /
`CANCEL` / `CONTROLLED` / `PROTECTIVE` / `EMERGENCY`），以及新错误码
`LEASE_GENERATION_STALE`；代次不匹配的租约视为过期，停止或复位会使此前所有
租约失效，旧载荷在同一个 minor 版本内仍然有效。

IDL 与 ROS 消息集在 v0.5.0 由 14 增至 15 msg；srv 与 action 自 v0.1 起未变
（15 msg / 10 srv / 1 action）。当前契约哈希为 `sha256:e2688e93…`（v0.9.0）；v0.3.0 因
IDL 与 schema 变化而改变哈希，v0.4.0 因 capability-manifest schema 纳入哈希
而再次变化，v0.5.0 因 `SkillIntent.msg` 及其 schema 条目、v0.6.0 因
robot-profile v2 schema、v0.7.0 因 IDL 注释/messages schema/backend schema、
v0.8.0 因租约/安全消息、messages schema 与错误码注册表、v0.9.0 因
`skill-consumer.v1.schema.json` 纳入哈希而变化（v0.9.0 未改动 IDL）。钉在旧哈希的
消费者必须重新钉住。TypeScript 绑定仍按 M2.3 计划。

## 4. 依赖

- Ubuntu 24.04 上的 ROS 2 Jazzy（2026-12-02 起的生态与 CI 基线）
- Python ≥ 3.12：`jsonschema`、`PyYAML`、`pytest`（仅测试）
- 无硬件、无设备、无运行时节点

## 5. 快速开始

```bash
# 契约测试（纯 Python，无需 ROS）
python3 -m pytest -q

# 契约门禁
python3 tools/generate_manifest.py --check
python3 tools/check_schemas.py
python3 tools/check_no_hardware.py

# 构建 ROS 接口包
source /opt/ros/jazzy/setup.bash
colcon build --base-paths ros2_ws/src --packages-select jcheng_interfaces
source install/setup.bash
ros2 interface show jcheng_interfaces/msg/MotionCommand
```

`tools/generate_manifest.py --write` 在契约变更后重建清单；CI 用 `--check`
拒绝过期清单。

## 6. 约束

- 契约不提供原始舵机寄存器、任意占空比、直接厂商话题原语。
- 运动只通过 `ExecuteMotion`；状态必须标注 `truth` 与 `verification`。
- 契约变更先于消费者变更；运行时用契约哈希握手。
- 不修改 `jcheng-manipulation v1.0.0` 的标签、证据或实验历史。

## 7. 验证状态

| 结论 | 状态 | 证据 |
|---|---|---|
| IDL/Schema/OpenAPI/错误码 parity | 已验证（L0–L1） | 54 项契约测试；`contract-ci` |
| 契约哈希与清单一致 | 已验证（L0） | `interface_manifest.json`（`sha256:e2688e93…`）；`generate_manifest.py --check` |
| 无硬件原语/无运行时节点 | 已验证（L0） | `check_no_hardware.py`；仓库门禁 |
| robot-profile v2 与离线产物契约 | 已验证（L0） | `tests/test_schemas.py`、`tests/test_offline_artifact_contract.py` |
| `SERVO` 运动类型与 `ethernet_arm` backend 块 | 已验证（L0） | `msg/MotionCommand.msg`；`schemas/robot-profile.v2.schema.json`；`tests/test_schemas.py` |
| 租约/安全代次与停止类型 | 已验证（L0） | `msg/ControlLease.msg`、`msg/SafetyState.msg`；`schemas/error-codes.v1.json`；`tests/test_schemas.py` |
| 版本源一致于 0.9.0 | 已验证（L0） | `VERSION`、`pyproject.toml`、`interface_manifest.json`、`CHANGELOG.md`（`scripts/check_repo_gate.sh`；2026-12-10 本地运行） |
| TypeScript 绑定 | 未提供 | 计划在 M2.3 |

完整报告：[ACCEPTANCE.md](ACCEPTANCE.md)。

## 8. 相关仓库

- [`jcheng-system`](https://github.com/JCHENG-Robotics/jcheng-system) — 契约的主要运行时消费者。
- [`jcheng-mobile`](https://github.com/JCHENG-Robotics/jcheng-mobile)、
  [`jcheng-perception`](https://github.com/JCHENG-Robotics/jcheng-perception) — 能力仓库。
- [`.github`](https://github.com/JCHENG-Robotics/.github) — 生态路线图、变更日志与验收。

## 9. 许可

许可证审查进行中；本仓库没有 `LICENSE`，默认版权保留。
详见 [LICENSE-REVIEW.md](LICENSE-REVIEW.md) 与 `.github` 仓库的完整清单。
