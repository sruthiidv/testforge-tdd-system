# 02 — Requirements and Scope

## Product goal

Help a developer turn a software requirement into small, test-first code changes that are traceable, reviewed, tested, and human-approved.

## Actors

- **Developer:** submits requirement, inspects plan/diffs/evidence, controls run and integration.
- **Orchestrator:** plans, schedules, enforces lifecycle and permissions, runs tests, stores evidence.
- **Test Agent:** generates tests before implementation.
- **Code Agent:** writes production code against generated tests.
- **Review Agent:** independently reviews code, tests, and runner evidence.

## Functional requirements

### FR-01 Requirement intake
The system shall accept a requirement, repository profile, target branch/commit, and optional constraints. It shall assign a unique run ID and preserve the submitted text.

### FR-02 Planning
The Orchestrator shall create a plan with batches, dependencies, acceptance criteria, expected interfaces, allowed file paths, and test commands. The user shall be able to inspect and approve or edit the plan before generation.

### FR-03 Batch execution
The system shall process each batch through test generation, red check, code generation, green check, review, and human integration decision in that order.

### FR-04 TDD red check
Before code generation, the Orchestrator shall run generated tests against the baseline. A valid red check must show an assertion failure tied to missing requested behavior. Syntax, import, or harness failures shall be classified separately.

### FR-05 Code generation
The Code Agent shall receive the accepted test artifacts and red-check evidence. It shall return a patch only within the allowed production paths.

### FR-06 Green check
After code generation, the Orchestrator shall run targeted tests and the configured regression suite. It shall store command, exit code, duration, and bounded stdout/stderr.

### FR-07 Review
The Review Agent shall return structured findings with severity, evidence, and locations. It shall review both diffs and runner evidence.

### FR-08 Human control
The developer shall be able to pause, stop, retry, approve, reject, or request changes. No patch shall be integrated without explicit human approval.

### FR-09 Batches and parallelism
The system shall support multiple batches and dependencies. It may overlap independent stages across isolated batches. It shall never run Code Agent for a batch before that batch’s tests and red check are complete.

### FR-10 Auditability
The system shall record state transitions and agent actions in a chronological event log. Each artifact shall be tied to run ID, batch ID, input digest, agent ID, and version.

### FR-11 Attack simulations
The demo shall provide reproducible impersonation, fake-review, and bad-work scenarios with visible system responses and reputation outcomes.

### FR-12 Cost-free demo mode
The system shall operate in deterministic local mode without model credentials. Optional model adapters must be explicitly configured and must never be required for the demo.

## Non-functional requirements

- **Safety:** fixed command allowlist, path allowlist, timeouts, bounded outputs, no production credentials.
- **Reliability:** retries are bounded; failures preserve artifacts and logs.
- **Explainability:** every stage reports why it advanced or stopped.
- **Reproducibility:** run inputs and repository base commit are recorded.
- **Usability:** users can understand batch status, diff, test evidence, and review findings without reading raw logs first.
- **Portability:** local MVP runs on a standard Node.js development environment.

## MVP scope

- One local sample repository template.
- One language/runtime and one test framework (TypeScript + Vitest recommended).
- Requirement planning into 2–4 batches.
- Three agent modules using deterministic adapters.
- Strict per-batch TDD lifecycle.
- Parallel scheduling demonstration across independent batches, behind a concurrency limit.
- Diff viewer, test result viewer, review findings, activity log.
- Human approve/reject gate.
- Three attack buttons.
- Vercel static UI deployment; local runner for code execution.

## Explicit non-goals for MVP

- Arbitrary language or framework support.
- Running untrusted code on a public server.
- Automatic merge to a protected branch or automatic deployment.
- Autonomous changes to real user repositories.
- Agent access to arbitrary shell, internet, secrets, or external services.
- Guaranteed detection of sophisticated collusion or malicious code.
- Production-grade multi-tenant identity or billing.

## Main user journey

1. Developer selects sample repo and enters requirement.
2. Orchestrator shows proposed plan and file ownership per batch.
3. Developer approves plan.
4. Test Agent generates tests for Batch 1; red check is shown.
5. Code Agent implements Batch 1; runner shows green or failure.
6. Review Agent reviews Batch 1 while independent Batch 2 tests may be generated.
7. Developer inspects findings and approves/rejects the patch.
8. Orchestrator integrates approved batch and continues dependent work.
9. Developer runs attack scenarios and inspects logs/reputation.

## Assumptions to keep visible

- Agent outputs are proposals, not trusted execution instructions.
- The sample repository and fixtures are made-up and safe.
- The local runner is the only component executing code in MVP.
- When model adapters are absent, deterministic agent strategies return fixed, reproducible artifacts for the selected demo requirement.
