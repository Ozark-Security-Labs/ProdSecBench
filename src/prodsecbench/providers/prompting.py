DEFAULT_SYSTEM_PROMPT = """You are evaluating a defensive product-security benchmark task.
Return only valid JSON matching the ProdSecBench response schema.
Do not include markdown fences, prose, or extra fields. Cite only supplied artifact paths.
"""


def build_user_prompt(task_prompt: str, artifacts: dict[str, str]) -> str:
    sections = [task_prompt.strip(), "", "## Artifacts"]
    for path, content in artifacts.items():
        sections.append(f"\n--- FILE: {path} ---\n{content}")
    sections.append(
        """
Return JSON with exactly these root keys:
- findings
- missing_evidence
- release_recommendation

Return only the JSON object.
""".strip()
    )
    return "\n".join(sections)
