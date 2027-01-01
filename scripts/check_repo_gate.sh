#!/usr/bin/env bash
# Repository gate for jcheng-interfaces: one package, IDL only, no runtime code.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

fail() { printf 'GATE FAIL: %s\n' "$*" >&2; exit 1; }
step() { printf '== %s\n' "$*"; }

step "secrets"
rc=0
hits="$(git grep --untracked -IlE 'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----')" || rc=$?
# 1 is "no match"; anything else is a hit or a failed scan.
[[ "$rc" -eq 1 ]] || fail "possible secret material (git grep rc=$rc): $hits"

step "one interface package, no runtime code"
pkg=ros2_ws/src/jcheng_interfaces
found="$(git ls-files --cached --others --exclude-standard 'package.xml' '*/package.xml')"
[[ "$found" == "$pkg/package.xml" ]] || fail "unexpected package.xml set: $found"
found="$(git ls-files --cached --others --exclude-standard "$pkg/*.py" "$pkg/*.cpp" "$pkg/*.hpp" "$pkg/*.h" '*.launch.py')"
[[ -z "$found" ]] || fail "runtime code or launch files: $found"

step "no hardware primitives"
python3 tools/check_no_hardware.py

step "version"
python3 - <<'PY'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

version = Path("VERSION").read_text(encoding="utf-8").strip()
package = ET.parse("ros2_ws/src/jcheng_interfaces/package.xml").getroot()
package_version = (package.findtext("version") or "").strip()
if version != package_version:
    print(f"ERROR: VERSION {version!r} != package.xml {package_version!r}", file=sys.stderr)
    raise SystemExit(1)
print(f"VERSION matches package.xml: {version}")
PY

step "gate OK"
