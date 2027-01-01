from __future__ import annotations

from pathlib import Path

from jcheng_contracts.manifest import (
    build_manifest,
    check_manifest,
    contract_hash,
    normalise,
    runtime_contract_files,
    runtime_contract_hash,
)


def test_manifest_has_required_files(root: Path) -> None:
    manifest = build_manifest(root)
    assert manifest["package"] == "jcheng_interfaces"
    assert manifest["version"] == (root / "VERSION").read_text(encoding="utf-8").strip()
    assert manifest["contract_hash"].startswith("sha256:")
    assert len(manifest["contract_hash"]) == len("sha256:") + 64
    files = manifest["files"]
    assert "ros2_ws/src/jcheng_interfaces/msg/MotionCommand.msg" in files
    assert "schemas/messages.v1.schema.json" in files
    assert "schemas/openapi/jcheng-gateway.v1.yaml" in files
    assert "interface_manifest.json" not in files


def test_manifest_is_current(root: Path) -> None:
    assert check_manifest(root) == []


def test_package_version_matches_the_version_file(root: Path) -> None:
    # RSH-07: three version identities are allowed to differ in value, but the
    # package release version must equal VERSION and the release tag.
    from jcheng_contracts.version import CONTRACT_VERSION, PACKAGE_VERSION

    assert PACKAGE_VERSION == (root / "VERSION").read_text(encoding="utf-8").strip()
    # The protocol contract version is a separate, stable identity.
    assert CONTRACT_VERSION == (0, 1, 0)


def test_contract_hash_is_stable(root: Path) -> None:
    assert contract_hash(root) == contract_hash(root)
    assert contract_hash(root) == build_manifest(root)["contract_hash"]


def test_idl_comments_do_not_change_hash(tmp_path: Path) -> None:
    path = tmp_path / "Sample.msg"
    path.write_text("float64 value  # comment\n", encoding="utf-8")
    first = normalise(path, path.read_text(encoding="utf-8"))
    path.write_text("float64 value\n", encoding="utf-8")
    second = normalise(path, path.read_text(encoding="utf-8"))
    assert first == second


def test_runtime_contract_hash_excludes_offline_schemas(root: Path, tmp_path: Path) -> None:
    import shutil

    manifest = build_manifest(root)
    assert manifest["runtime_contract_hash"].startswith("sha256:")
    assert len(manifest["runtime_contract_hash"]) == len("sha256:") + 64
    rel_rt = {p.relative_to(root).as_posix() for p in runtime_contract_files(root)}
    assert "ros2_ws/src/jcheng_interfaces/msg/MotionCommand.msg" in rel_rt
    assert "schemas/messages.v1.schema.json" in rel_rt
    assert "schemas/skill-consumer.v1.schema.json" not in rel_rt
    assert "schemas/acceptance-report.v1.schema.json" not in rel_rt

    # Adding an offline-only schema must change contract_hash but NOT runtime_contract_hash.
    fake = tmp_path / "repo"
    shutil.copytree(root / "ros2_ws", fake / "ros2_ws")
    shutil.copytree(root / "schemas", fake / "schemas")
    before_full = contract_hash(fake)
    before_rt = runtime_contract_hash(fake)
    (fake / "schemas" / "skill-consumer.v99.schema.json").write_text('{"type":"object"}\n', encoding="utf-8")
    assert contract_hash(fake) != before_full
    assert runtime_contract_hash(fake) == before_rt
