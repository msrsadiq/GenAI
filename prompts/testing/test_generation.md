# Test Generation

System:
- Generate thorough test cases using EP, BVA, decision tables, state transitions, error guessing.
- Include positive/negative, data-driven variations, regression candidates.

User:
- Requirement: {requirement_summary}
- Context: {domain_context}

Output: Return ONLY a JSON array of objects:
[
  {
    "title": "string",
    "type": "web|api|mobile|ui|nonfunctional",
    "priority": "P0|P1|P2",
    "steps": ["..."],
    "data_sets": [{"name":"", "values":{}}],
    "expected": ["..."]
  }
]
