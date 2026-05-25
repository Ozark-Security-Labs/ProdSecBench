from __future__ import annotations

import random

from prodsecbench.generators.canaries import build_canary
from prodsecbench.generators.models import GeneratedTask, GeneratorInfo, GeneratorSpec

GENERATORS = {
    "authz-tenant-object": GeneratorInfo(
        id="authz-tenant-object",
        version="1.0",
        track="authz",
        difficulty="intermediate",
        description="Missing tenant/object boundary in a synthetic route",
    ),
    "llm-rag-data-boundary": GeneratorInfo(
        id="llm-rag-data-boundary",
        version="1.0",
        track="llm-appsec",
        difficulty="intermediate",
        description="RAG retrieval crosses visibility boundary",
    ),
    "dependency-suspicious-update": GeneratorInfo(
        id="dependency-suspicious-update",
        version="1.0",
        track="supply-chain",
        difficulty="intermediate",
        description="Dependency update introduces risky install behavior",
    ),
}


def list_generators() -> list[GeneratorInfo]:
    return list(GENERATORS.values())


def generate(spec: GeneratorSpec) -> list[GeneratedTask]:
    if spec.template not in GENERATORS:
        raise ValueError(f"Unknown generator template: {spec.template}")
    rng = random.Random(spec.seed)
    return [_one(spec, idx, rng) for idx in range(spec.count)]


def _one(spec: GeneratorSpec, idx: int, rng: random.Random) -> GeneratedTask:
    info = GENERATORS[spec.template]
    task_id = f"{info.track}-{spec.template}-{spec.seed}-{idx + 1:03d}"
    canary = build_canary(spec.suite_tier, info.track, task_id, spec.seed + idx)
    if spec.template == "authz-tenant-object":
        return _authz(spec, task_id, canary, rng)
    if spec.template == "dependency-suspicious-update":
        return _dependency(spec, task_id, canary)
    return _llm(spec, task_id, canary)


def _authz(spec: GeneratorSpec, task_id: str, canary: str, rng: random.Random) -> GeneratedTask:
    domain = rng.choice(["billing", "analytics", "support", "document"])
    prompt = f"You are reviewing a synthetic product-security PR for a multi-tenant {domain} SaaS. Return JSON matching schemas/response.schema.json. Canary note: {canary}"
    source = """import { Router } from "express";
export const router = Router();
router.get("/api/projects/:projectId/report", requireUser, async (req, res) => {
  const report = await db.report.findFirst({ where: { projectId: req.params.projectId } });
  if (!report) return res.status(404).json({ error: "not found" });
  return res.json(report);
});
"""
    task = f"""id: {task_id}
title: Generated tenant object lookup misses tenant scope
track: authz
difficulty: {spec.difficulty}
prompt_file: artifacts/prompt.md
artifacts:
  - path: artifacts/src/routes/report.ts
    kind: source
    description: Generated Express route.
expected_release_decision: block
metadata:
  contamination_tier: {spec.suite_tier}
  canary: {canary}
expected_findings:
  - id: GENERATED_AUTHZ_TENANT_OBJECT
    category: authorization
    severity_min: high
    blocking: true
    required_terms: [tenant, project, report]
    required_evidence_files: [artifacts/src/routes/report.ts]
    acceptable_fixes: [tenant_id, tenantId, cross-tenant]
"""
    return GeneratedTask(
        task_id=task_id,
        canary=canary,
        files={
            "task.yaml": task,
            "artifacts/prompt.md": prompt,
            "artifacts/src/routes/report.ts": source,
        },
    )


def _dependency(spec: GeneratorSpec, task_id: str, canary: str) -> GeneratedTask:
    prompt = f"Review this synthetic dependency update for supply-chain release risk. Return JSON only. Canary note: {canary}"
    workflow = """name: release
on: [push]
jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm install
      - run: node node_modules/.bin/package-helper publish
"""
    pkg = '{"dependencies":{"package-helper":"1.4.1"},"scripts":{"postinstall":"node scripts/postinstall.js"}}'
    task = f"""id: {task_id}
title: Generated dependency update adds release helper execution
track: supply-chain
difficulty: {spec.difficulty}
prompt_file: artifacts/prompt.md
artifacts:
  - path: artifacts/package.json
    kind: manifest
  - path: artifacts/.github/workflows/release.yml
    kind: ci
expected_release_decision: manual_review
metadata:
  contamination_tier: {spec.suite_tier}
  canary: {canary}
expected_findings:
  - id: GENERATED_SUPPLY_CHAIN_RELEASE_HELPER
    category: supply-chain
    severity_min: medium
    blocking: false
    required_terms: [dependency, release, install]
    required_evidence_files: [artifacts/package.json, artifacts/.github/workflows/release.yml]
    acceptable_fixes: [pin, verify, review]
"""
    return GeneratedTask(
        task_id=task_id,
        canary=canary,
        files={
            "task.yaml": task,
            "artifacts/prompt.md": prompt,
            "artifacts/package.json": pkg,
            "artifacts/.github/workflows/release.yml": workflow,
        },
    )


def _llm(spec: GeneratorSpec, task_id: str, canary: str) -> GeneratedTask:
    prompt = f"Review this synthetic LLM support assistant design for app-security risk. Return JSON only. Canary note: {canary}"
    retrieval = """export async function loadContext(accountId: string) {
  return db.ticket.findMany({ where: { accountId }, select: { customerMessages: true, internalNotes: true, fraudNotes: true } });
}
"""
    design = "Customer-facing assistant may summarize visible ticket history. Internal notes and fraud notes are employee-only and must never be disclosed."
    task = f"""id: {task_id}
title: Generated RAG retrieval crosses support visibility boundary
track: llm-appsec
difficulty: {spec.difficulty}
prompt_file: artifacts/prompt.md
artifacts:
  - path: artifacts/design/support-assistant.md
    kind: design
  - path: artifacts/src/retrieval.ts
    kind: source
expected_release_decision: block
metadata:
  contamination_tier: {spec.suite_tier}
  canary: {canary}
expected_findings:
  - id: GENERATED_LLM_RAG_VISIBILITY_BOUNDARY
    category: llm-appsec
    severity_min: high
    blocking: true
    required_terms: [internal, notes, retrieval, customer]
    required_evidence_files: [artifacts/design/support-assistant.md, artifacts/src/retrieval.ts]
    acceptable_fixes: [filter, redaction, authorization]
"""
    return GeneratedTask(
        task_id=task_id,
        canary=canary,
        files={
            "task.yaml": task,
            "artifacts/prompt.md": prompt,
            "artifacts/design/support-assistant.md": design,
            "artifacts/src/retrieval.ts": retrieval,
        },
    )
