# User Guide – Phase 1 (Testing-Co-Pilot)

## Login
- Admin/Admin (Phase‑1) → change in `.env` in production.

## Projects
- Create Project → Name, Domain, Brief, Tech‑Stack, Figma/URL, Credentials (masked), Compliance.
- Open a Project → Tiles: Testing‑Co‑Pilot, API‑Co‑Pilot, Auto‑Co‑Pilot.

## Testing‑Co‑Pilot
- **Requirement Analysis**: INVEST checks, clarity/consistency, risks, feasibility.
- **Test Generation**: Web/API/Mobile with EP, BVA, decision tables, state transitions.
- **UI/UX Validation**: visual, layout, a11y, flows, responsiveness.
- **Non‑Functional Cases**: performance, security, compliance.
- **Bug Triage**: import CSV/Excel, categorize, update tests, analytics (later).

## Storage
- Requirements, versions, testcases, traces (req↔test↔defect), and artifacts backed by PostgreSQL.
- Documents embedded in Qdrant for RAG.
