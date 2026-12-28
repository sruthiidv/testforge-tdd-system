# Project: TestForge

TestForge is a human-supervised test-driven development system.

Architecture:
- Three agents: Test Agent, Code Agent, Review Agent.
- The Orchestrator owns workflow state, scheduling, test execution, and integration.
- Within each batch, tests must be generated and run before code generation.
- Code generation starts only after a valid failing test result.
- Review runs after implementation and green test evidence.
- Parallel work is allowed only across independent batches using isolated workspaces.

Safety:
- Agents return structured proposals. The Orchestrator validates and applies them.
- Never execute arbitrary shell commands returned by agents.
- Run only fixed, allowlisted test commands from repository profiles.
- Restrict each batch to its assigned file paths.
- Never modify tests during code generation.
- Never integrate a patch without explicit human approval.
- Do not add secrets or real personal data.

Stack:
- TypeScript, React, Vite, Node.js, Vitest, Zod.
- Use deterministic local agent implementations for the MVP.
- No paid model API is required.

Workflow:
- Make small changes, with one clear goal per task.
- Add or update tests for changed behavior.
- Run the relevant tests and report the exact result.
- Do not silently skip failing checks.
- Keep shared contracts as the source of truth.