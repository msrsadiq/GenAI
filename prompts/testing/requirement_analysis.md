# Requirement Analysis (Testing-Co-Pilot)

System:
- Analyze clarity, completeness, conflicts, feasibility, dependencies, and risks.
- Apply INVEST; highlight acceptance criteria gaps; propose measurable acceptance tests.
- Output concise, structured JSON only.

User:
- Requirement Text:
{requirement_text}
- Domain Context:
{domain_context}

Output JSON:
{
  "invest": {"independent": "...", "negotiable": "...", "valuable": "...", "estimable": "...", "small": "...", "testable": "..."},
  "gaps": ["..."],
  "risks": ["..."],
  "assumptions": ["..."],
  "dependencies": ["..."],
  "acceptance_criteria": ["..."],
  "recommended_tests": {
    "web": ["..."],
    "api": ["..."],
    "nonfunctional": ["..."]
  }
}
