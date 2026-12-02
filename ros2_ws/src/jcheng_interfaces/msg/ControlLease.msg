# Exclusive control lease for one or more scopes.
string lease_id
string holder

# arm | gripper | base | full
string scope

# Empty applies to every chain in scope; otherwise one profile chains[].id.
string chain_id

# exclusive
string mode

# 100 operator, 60 application, 40 teleop, 20 learning, 10 diagnostics.
uint8 priority
bool deadman_required

# Safety generation this lease is bound to. 0 means "generation not enabled"
# and keeps the pre-generation behavior for one minor version; a lease issued
# by a generation-aware system is always >= 1. A lease whose generation does
# not match the current SafetyState.safety_generation is stale and must be
# rejected: a stop/reset invalidates every lease issued before it.
uint64 generation

builtin_interfaces/Time issued_at
builtin_interfaces/Time expires_at
ContractVersion contract
