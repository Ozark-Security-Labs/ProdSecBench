from __future__ import annotations

import hashlib


def build_canary(suite_tier: str, track: str, task_id: str, seed: int) -> str:
    digest = hashlib.sha256(f"{suite_tier}:{track}:{task_id}:{seed}".encode()).hexdigest()[:10]
    return f"OSL-CANARY-prodsecbench-{suite_tier}-{track}-{task_id}-{digest}"
