# A bounded skill proposal from a policy. Not motion authority and not a
# trajectory command; the system decides whether it becomes motion.
std_msgs/Header header
uint64 seq
string intent_id
string idempotency_key
string source
ContractVersion contract

# Model and profile identity; the system checks both.
string model_id
string model_sha256
string profile_id
string profile_version
string profile_hash

# Observation provenance. Liveness uses arrival time, not this stamp.
builtin_interfaces/Time observation_stamp
uint32 observation_age_max_ms

# Proposal body: a flat chunk in the profile action order.
string chain_id
string[] joint_names
uint32 steps
float64[] positions
float64[] gripper_positions
string gripper_unit
float64 step_interval_s
float64 max_velocity_rad_s
float64 duration_s
bool require_measured_state
