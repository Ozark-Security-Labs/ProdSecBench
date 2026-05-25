from pathlib import Path

from typer.testing import CliRunner

from prodsecbench.cli import app
from prodsecbench.sealed.models import SealedSuitePublicManifest
from prodsecbench.sealed.pack import seal_suite, unpack_pack, verify_pack


def test_sealed_pack_roundtrip_and_manifest(tmp_path):
    pack = tmp_path / "public-smoke.psbpack"
    manifest = seal_suite(
        Path("tasks/public-smoke"), pack, suite_id="test-suite", passphrase="secret"
    )
    assert pack.exists()
    assert manifest.task_count == 1
    assert verify_pack(pack, manifest)
    unpacked = unpack_pack(pack, tmp_path / "unpacked", passphrase="secret")
    assert (unpacked / "authz-idor-001/task.yaml").exists()


def test_cli_seal_verify_unpack(tmp_path, monkeypatch):
    monkeypatch.setenv("PRODSECBENCH_SEAL_PASSPHRASE", "secret")
    pack = tmp_path / "suite.psbpack"
    runner = CliRunner()
    result = runner.invoke(
        app, ["seal-suite", "tasks/public-smoke", str(pack), "--suite-id", "cli-suite"]
    )
    assert result.exit_code == 0
    manifest = pack.with_suffix(".manifest.json")
    assert manifest.exists()
    parsed = SealedSuitePublicManifest.model_validate_json(manifest.read_text())
    assert parsed.suite_id == "cli-suite"
    result = runner.invoke(app, ["verify-sealed-pack", str(pack), str(manifest)])
    assert result.exit_code == 0
    result = runner.invoke(app, ["unpack-sealed-pack", str(pack), str(tmp_path / "out")])
    assert result.exit_code == 0


def test_unpack_refuses_non_empty_without_force(tmp_path):
    pack = tmp_path / "suite.psbpack"
    seal_suite(Path("tasks/public-smoke"), pack, suite_id="x", passphrase="secret")
    out = tmp_path / "out"
    out.mkdir()
    (out / "x").write_text("x")
    try:
        unpack_pack(pack, out, passphrase="secret")
    except FileExistsError:
        return
    raise AssertionError("expected FileExistsError")
