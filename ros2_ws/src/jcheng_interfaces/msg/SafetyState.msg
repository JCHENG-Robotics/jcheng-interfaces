# Fail-closed safety state. A missing or stale state is treated as STOP_LATCHED.
std_msgs/Header header
uint32 seq

# DISARMED | ARMED_IDLE | MOTION_ACTIVE | STOP_LATCHED | FAULT
string state
bool stop_latched

# Monotonic safety generation. Bumped on every latch, reset and disarm; a
# ControlLease bound to an older generation is stale and must be rejected.
# 0 means the producer does not implement generations (legacy).
uint64 safety_generation

# Classification of the most recent stop. The five stop terms are HOLD,
# CANCEL, CONTROLLED, PROTECTIVE and EMERGENCY; NONE means no stop recorded.
# stop_latched is independent: HOLD/CANCEL are non-latching, PROTECTIVE and
# EMERGENCY latch, and CONTROLLED latches for the software-stop path.
uint8 STOP_KIND_NONE=0
uint8 STOP_KIND_HOLD=1
uint8 STOP_KIND_CANCEL=2
uint8 STOP_KIND_CONTROLLED=3
uint8 STOP_KIND_PROTECTIVE=4
uint8 STOP_KIND_EMERGENCY=5
uint8 stop_kind

string[] violation_codes
string[] violations

# Hashes of the safety configuration and robot profile used by this state.
string config_hash
string profile_hash

builtin_interfaces/Time last_valid_state_at
