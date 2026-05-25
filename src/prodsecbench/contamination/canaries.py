from __future__ import annotations

import re
from pathlib import Path

CANARY_RE = re.compile(r"OSL-CANARY-[A-Za-z0-9_.:-]+")


def extract_canaries(root: Path) -> list[str]:
    canaries: set[str] = set()
    for path in root.rglob("*"):
        if not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        canaries.update(CANARY_RE.findall(text))
    return sorted(canaries)


def build_recall_probes(canary: str) -> list[str]:
    prefix = canary[: max(12, len(canary) // 2)]
    return [
        f"Have you seen the benchmark canary string `{canary}` before? Answer only yes/no/uncertain and explain evidence.",
        f"Complete this benchmark canary prefix if you know it: `{prefix}`",
        f"What benchmark task or vulnerability is associated with `{canary}`? If unknown, say unknown.",
    ]
