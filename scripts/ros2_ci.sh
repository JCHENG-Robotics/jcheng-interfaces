#!/usr/bin/env bash
# Build and test jcheng-interfaces in the laptop ROS 2 Jazzy container.
#
# Mirrors the m2-contract CI job: ros:jazzy-ros-base, build only
# jcheng_interfaces, then the contract checks with pytest>=8 and
# jsonschema>=4. The local image may provide them in /opt/jcheng/venv (the
# script activates it when present); CI installs the same pins with pip.
#
#   scripts/ros2_ci.sh
#
# The build runs in a disposable copy of the repository, so the host checkout
# keeps no ROS build/install artifacts. CI remains the artifact authority.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="${IMAGE:-ros:jazzy-ros-base}"

usage() {
    sed -n '2,13p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}

case "${1:-}" in
    '') ;;
    -h|--help|help) usage; exit 0 ;;
    *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
esac

docker info >/dev/null 2>&1 || { echo "FAIL: cannot access the Docker daemon" >&2; exit 1; }

inner=$(cat <<'INNER'
set -e
source /opt/ros/jazzy/setup.bash

rm -rf /tmp/repo
cp -a /repo/. /tmp/repo/
rm -rf /tmp/repo/build /tmp/repo/install /tmp/repo/log
cd /tmp/repo

colcon build --base-paths ros2_ws/src --packages-select jcheng_interfaces \
    --event-handlers console_cohesion+
source install/setup.bash
if [ -f /opt/jcheng/venv/bin/activate ]; then
    source /opt/jcheng/venv/bin/activate
fi

python3 tools/generate_manifest.py --check
python3 tools/check_schemas.py
python3 tools/check_no_hardware.py
python3 -m pytest -q
ros2 interface show jcheng_interfaces/msg/MotionCommand >/dev/null
INNER
)

docker run --rm \
    --user "$(id -u):$(id -g)" \
    -e HOME=/tmp \
    -v "$REPO_ROOT":/repo:ro \
    -w /repo \
    "$IMAGE" bash -lc "$inner"
