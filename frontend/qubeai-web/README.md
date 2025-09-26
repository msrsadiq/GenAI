# qubeai-web (Next.js)

## Pages (proposed)
- `/login` (Admin only in Phase‑1)
- `/projects` (list + create)
- `/projects/[id]` → tiles for Testing‑Co‑Pilot / API‑Co‑Pilot / Auto‑Co‑Pilot
- `/projects/[id]/testing/requirements`
- `/projects/[id]/testing/generate`
- `/settings/llm` (project‑scoped), mask secrets

## Components
- ProjectCard, RequirementEditor, TestGrid, PromptPreview, CoverageBar

## State
- React Query for API; Zod for schemas; Tailwind for UI.

> Implement actual Next.js app in upcoming commits.
