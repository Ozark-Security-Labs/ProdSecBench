from __future__ import annotations

from pathlib import Path

from prodsecbench.generators.models import GeneratedTaskManifest, GeneratorSpec
from prodsecbench.generators.templates import GENERATORS, generate


def write_generated_tasks(spec: GeneratorSpec, dry_run: bool = False) -> GeneratedTaskManifest:
    tasks = generate(spec)
    out = Path(spec.output)
    info = GENERATORS[spec.template]
    if out.exists() and any(out.iterdir()) and not spec.force and not dry_run:
        raise FileExistsError(f"Output directory {out} is not empty; pass --force to add tasks")
    if not dry_run:
        out.mkdir(parents=True, exist_ok=True)
    for task in tasks:
        tdir = out / task.task_id
        if not dry_run:
            tdir.mkdir(parents=True, exist_ok=True)
        for rel, content in task.files.items():
            if ".." in Path(rel).parts or Path(rel).is_absolute():
                raise ValueError(f"Unsafe generated path: {rel}")
            if not dry_run:
                p = tdir / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(content, encoding="utf-8")
    manifest = GeneratedTaskManifest(
        generator_id=info.id,
        generator_version=info.version,
        seed=spec.seed,
        suite_tier=spec.suite_tier,
        task_ids=[t.task_id for t in tasks],
        canaries=[t.canary for t in tasks],
    )
    if not dry_run:
        (out / "generation.manifest.json").write_text(
            manifest.model_dump_json(indent=2) + "\n", encoding="utf-8"
        )
    return manifest
