from __future__ import annotations
import hashlib
import os
import tarfile
import tempfile
from pathlib import Path
from prodsecbench.contamination.canaries import extract_canaries
from prodsecbench.sealed.models import SealedSuitePublicManifest
from prodsecbench.task_loader import discover_tasks, load_task
from prodsecbench.validation import validate_suite

MAGIC = b"PSBPACK1\n"


def _xor(data: bytes, key: bytes) -> bytes:
    if not key:
        raise ValueError("passphrase must not be empty")
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def _passphrase(passphrase: str | None, passphrase_env: str | None) -> str:
    value = passphrase or (os.getenv(passphrase_env) if passphrase_env else None)
    if not value:
        raise ValueError(
            "A passphrase or passphrase environment variable is required for sealed packs"
        )
    return value


def seal_suite(
    suite: Path,
    output_pack: Path,
    suite_id: str,
    suite_version: str = "0.1",
    passphrase: str | None = None,
    passphrase_env: str | None = None,
) -> SealedSuitePublicManifest:
    issues = validate_suite(suite)
    if issues:
        raise ValueError("Suite validation failed: " + "; ".join(issues))
    tasks = [load_task(p) for p in discover_tasks(suite)]
    with tempfile.NamedTemporaryFile() as tmp:
        with tarfile.open(tmp.name, "w:gz") as tar:
            tar.add(suite, arcname="suite", recursive=True)
        raw = Path(tmp.name).read_bytes()
    key = hashlib.sha256(_passphrase(passphrase, passphrase_env).encode()).digest()
    output_pack.parent.mkdir(parents=True, exist_ok=True)
    output_pack.write_bytes(MAGIC + _xor(raw, key))
    pack_hash = hashlib.sha256(output_pack.read_bytes()).hexdigest()
    difficulty_mix = {}
    for t in tasks:
        difficulty_mix[t.difficulty] = difficulty_mix.get(t.difficulty, 0) + 1
    manifest = SealedSuitePublicManifest(
        suite_id=suite_id,
        suite_version=suite_version,
        task_count=len(tasks),
        tracks=sorted({t.track for t in tasks}),
        difficulty_mix=difficulty_mix,
        pack_sha256=pack_hash,
        canary_count=sum(len(extract_canaries(p.parent)) for p in discover_tasks(suite)),
    )
    output_pack.with_suffix(".manifest.json").write_text(
        manifest.model_dump_json(indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def verify_pack(pack: Path, manifest: SealedSuitePublicManifest) -> bool:
    return hashlib.sha256(pack.read_bytes()).hexdigest() == manifest.pack_sha256


def unpack_pack(
    pack: Path,
    output_dir: Path,
    passphrase: str | None = None,
    passphrase_env: str | None = None,
    force: bool = False,
) -> Path:
    if output_dir.exists() and any(output_dir.iterdir()) and not force:
        raise FileExistsError(f"Output directory {output_dir} is not empty")
    data = pack.read_bytes()
    if not data.startswith(MAGIC):
        raise ValueError("Not a ProdSecBench sealed pack")
    key = hashlib.sha256(_passphrase(passphrase, passphrase_env).encode()).digest()
    raw = _xor(data[len(MAGIC) :], key)
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile() as tmp:
        tmp.write(raw)
        tmp.flush()
        with tarfile.open(tmp.name, "r:gz") as tar:
            output_root = output_dir.resolve()
            for member in tar.getmembers():
                target = (output_dir / member.name).resolve()
                try:
                    target.relative_to(output_root)
                except ValueError as exc:
                    raise ValueError(f"Unsafe archive member: {member.name}") from exc
                if member.issym() or member.islnk():
                    raise ValueError(f"Unsafe archive member: {member.name}")
            tar.extractall(output_dir)
    return output_dir / "suite"
