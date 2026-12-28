# TestForge Implementation Roadmap

## Current repository assessment

This roadmap is based on the current implementation, not on directory names
alone.

- `packages/contracts/src/index.ts` contains Zod schemas and inferred types for
  requirements, plans, patches, evidence, reviews, activity, agent envelopes,
  and reputation. It also defines batch transitions and validates the
  test-first code-generation gate.
- `packages/contracts/src/index.test.ts` covers valid and invalid contracts,
  transitions, and red-check gating.
- `apps/orchestrator/src/main.ts` exposes only a localhost health endpoint.
  Planning, workflow state, scheduling, runner integration, and persistence
  have not been implemented.
- `apps/web/src/App.tsx` renders the TestForge title and empty Agents, Batches,
  and Activity sections. It does not yet provide the UI shell described in the
  SDD.
- `apps/web/src/App.test.tsx` checks only the title and those three empty
  sections.
- `examples/task-manager-ts/README.md` is a placeholder; the sample project,
  tests, and repository test profile do not exist.
- Agent, runner, workspace, and trust implementation is not present; their
  package READMEs are placeholders.
- The root pnpm workspace includes `apps/*`, `packages/*`, and `examples/*`.
  Existing scripts are `dev`, `dev:web`, `dev:orchestrator`, `build`,
  `build:orchestrator`, `build:web`, `typecheck`, and `test`.

Verification before this roadmap's Phase 1 work:

- `corepack pnpm test -- packages/contracts/src/index.test.ts apps/web/src/App.test.tsx`
  — passed: 2 test files, 14 tests.
- `corepack pnpm typecheck` — passed for the web, orchestrator, and contracts
  TypeScript projects.

## Cross-cutting workflow and safety requirements

Every batch follows this order:

1. Generate and validate the batch's tests.
2. Run those tests on the baseline and record a valid assertion-failure red
   check.
3. Generate production code only after the tests and valid red evidence exist.
4. Run targeted and regression tests and record green evidence.
5. Review the patches and evidence.
6. Wait for explicit human approval before integration.

Harness errors, syntax/import/setup failures, timeouts, runner errors, and
unexpected passes are not valid red checks. They must not unlock code
generation. The Orchestrator owns and validates lifecycle transitions; agent
responses are proposals rather than trusted commands or state changes.

Parallel execution is allowed only between independent eligible batches in
isolated workspaces. The ordering above remains serial within each batch.
Dependent code waits for dependency integration, each workspace has one active
writer, and integration is serialized.

Agent-provided commands are never executed. The runner accepts only a fixed
repository-profile command, enforces time and output limits, and runs locally
against a disposable sample workspace without inherited secrets or network
access. Patches are constrained to batch-assigned paths. Persistence records
state, artifacts, runner evidence, decisions, and a chronological event
history. Human pause, stop, retry, approve, reject, and request-changes actions
remain explicit controls; no patch is integrated without human approval.

## Ordered implementation phases

### Phase 0 — Sample repository and test profile

**Status:** Missing; the example directory currently contains only a README.

**Goal:** Provide the safe, disposable TypeScript/Vitest task-manager project
and a repository profile the runner can invoke by ID.

**Expected files/areas:**

- `examples/task-manager-ts/package.json`
- `examples/task-manager-ts/src/`
- `examples/task-manager-ts/tests/`
- Repository-profile configuration in the runner or a profile file owned by
  the runner; it must not accept a free-form agent command.

**Acceptance criteria:**

- The made-up task utility supports the demo requirement: create tasks, list
  tasks, complete an existing task, handle unknown IDs, and reject blank
  titles.
- Baseline tests run with the declared Vitest profile.
- The example contains no secrets or real personal data.

**Verification commands** (to be enabled by this phase):

- `pnpm --dir examples/task-manager-ts test`
- `pnpm test -- examples/task-manager-ts/tests`

**Depends on:** Existing root Node/pnpm setup. This phase is required before
end-to-end workflow phases.

### Phase 1 — Contracts and UI shell

**Status:** Complete for the static UI and shared-contract shell. The sample
repository and live Orchestrator remain unimplemented.

**Goal:** Establish validated shared data contracts and a presentational
dashboard that can display the TDD workflow from clearly labeled static
fixtures.

**Expected files/areas:**

- `packages/contracts/src/index.ts` and
  `packages/contracts/src/index.test.ts`
- `apps/web/src/pages/`, `apps/web/src/components/`, and `apps/web/src/state/`
- `apps/web/src/App.tsx`, `apps/web/src/styles.css`, and UI tests
- Root TypeScript and Vitest configuration only as needed to include the
  contracts package and its tests.

**Acceptance criteria:**

- Shared schemas/types cover requirement input, run/batch plans, agent
  envelopes, patches, test evidence, review findings, and activity events.
- Batch transitions are centrally defined; code generation is blocked unless
  generated test patches and a valid assertion-failure red check are present.
- The UI can present requirement intake, plan/batches, the three agent roles,
  test evidence, diff, review, activity, and human-control panels.
- Static fixtures are visibly identified as previews; no fixture implies a
  live Orchestrator run or performs integration.
- No UI code executes shell commands or holds provider secrets.

**Verification commands:**

- `pnpm test -- packages/contracts/src/index.test.ts apps/web/src/App.test.tsx`
- `pnpm typecheck`
- `pnpm build`

**Depends on:** Existing root workspace, React/Vite, Vitest, and contracts
package setup. A static-fixture UI does not need the sample repository.

### Phase 2 — Orchestrator single-batch planning and workflow

**Status:** Missing beyond the health endpoint.

**Goal:** Add requirement intake, a static planner, plan approval, centrally
validated batch state transitions, and workflow events for a single batch.

**Expected files/areas:**

- `apps/orchestrator/src/http/routes/`
- `apps/orchestrator/src/workflows/`
- `apps/orchestrator/src/main.ts`
- Focused Orchestrator workflow and route tests
- Shared contracts consumed from `packages/contracts/`

**Acceptance criteria:**

- Create and retrieve a run with a validated plan and batch identifiers.
- A user can approve or reject a plan before work starts.
- Invalid lifecycle transitions are rejected centrally.
- Retry attempts preserve prior attempt history and inputs.
- This phase does not execute generated code or integrate a patch.

**Verification commands:**

- `pnpm test -- apps/orchestrator/src/workflows`
- `pnpm test -- apps/orchestrator/src/http`
- `pnpm typecheck`

**Depends on:** Phases 0 and 1.

### Phase 3 — Test-first generation and valid red checks

**Status:** Missing.

**Goal:** Generate test proposals, validate test-only paths, apply tests in a
disposable workspace, and classify the baseline result before code generation.

**Expected files/areas:**

- `packages/agents/test-agent/`
- `packages/workspace/` patch validation and isolated workspace support
- `packages/runner/` fixed profile execution and red-check classification
- Orchestrator workflow integration and focused tests

**Acceptance criteria:**

- The Test Agent can propose tests only for assigned test paths.
- The Orchestrator validates schemas and paths before applying proposals.
- Red evidence is accepted only for an assertion failure tied to missing
  behavior.
- Harness/setup errors, timeouts, runner errors, and unexpected passes block
  code generation and are reported distinctly.
- The agent cannot select or return a shell command for execution.

**Verification commands:**

- `pnpm test -- packages/agents/test-agent`
- `pnpm test -- packages/workspace`
- `pnpm test -- packages/runner`
- `pnpm test -- apps/orchestrator/src/workflows`
- `pnpm typecheck`

**Depends on:** Phases 0, 1, and 2.

### Phase 4 — Code generation and green checks

**Status:** Missing.

**Goal:** Generate production proposals from accepted tests and exact red
evidence, then run targeted and regression checks through the fixed runner.

**Expected files/areas:**

- `packages/agents/code-agent/`
- `packages/runner/` fixed test profiles, limits, and evidence
- `packages/workspace/` production-patch path checks
- Orchestrator workflow tests

**Acceptance criteria:**

- Code Agent starts only after the batch's valid red evidence is recorded.
- Its input contains the accepted test artifacts and matching red evidence.
- Code patches cannot alter tests, runner configuration, workflow state, or
  paths outside the batch's production allowlist.
- Green evidence records profile ID, exit code, duration, counts, and bounded
  output excerpts.
- Failed green checks remain failures and follow bounded retries.

**Verification commands:**

- `pnpm test -- packages/agents/code-agent`
- `pnpm test -- packages/runner`
- `pnpm test -- packages/workspace`
- `pnpm test -- apps/orchestrator/src/workflows`
- `pnpm typecheck`

**Depends on:** Phase 3.

### Phase 5 — Review and human integration gate

**Status:** Missing.

**Goal:** Review validated patches and runner evidence, present findings, and
require a human decision before integration.

**Expected files/areas:**

- `packages/agents/review-agent/`
- `apps/orchestrator/src/workflows/` review and decision gates
- `apps/orchestrator/src/http/routes/` decision endpoints
- `apps/web/src/` review/evidence presentation and controls

**Acceptance criteria:**

- Review findings include severity, category, details, optional location,
  evidence references, and blocking status.
- Failed green evidence or blocking findings prevent approval/integration.
- Review verdict remains advisory; Orchestrator gates are authoritative.
- Approve, reject, and request-changes decisions are recorded.
- Integration cannot happen without explicit human approval of the reviewed
  patch.

**Verification commands:**

- `pnpm test -- packages/agents/review-agent`
- `pnpm test -- apps/orchestrator/src/workflows`
- `pnpm test -- apps/orchestrator/src/http`
- `pnpm test -- apps/web/src`
- `pnpm typecheck`

**Depends on:** Phases 2 and 4.

### Phase 6 — Persistence, controls, and multi-batch scheduling

**Status:** Missing.

**Goal:** Persist reproducible runs and event history; add pause/stop/retry
controls and safely schedule independent batches.

**Expected files/areas:**

- `apps/orchestrator/src/persistence/`
- `apps/orchestrator/src/scheduler/`
- `apps/orchestrator/src/workflows/`
- `apps/orchestrator/src/http/routes/`
- `packages/workspace/` isolated worktrees and serialized integration
- `apps/web/src/` activity and run-control views

**Acceptance criteria:**

- Requirements, base refs, plan versions, artifacts, evidence, retries,
  decisions, and state changes persist across restarts.
- The event history is chronological and append-only from the application
  perspective.
- Pause stops new dispatch; stop cancels queued work and signals active work.
- Independent eligible stages may overlap only in separate workspaces.
- A dependent batch's code waits until dependencies are integrated; no two
  writers share a workspace; integration is serialized.
- Concurrency, time, patch-size, and log-size limits are enforced.

**Verification commands:**

- `pnpm test -- apps/orchestrator/src/persistence`
- `pnpm test -- apps/orchestrator/src/scheduler`
- `pnpm test -- packages/workspace`
- `pnpm test -- apps/web/src`
- `pnpm typecheck`

**Depends on:** Phases 0, 2, 3, 4, and 5.

### Phase 7 — Identity, reputation, and attack demonstrations

**Status:** Missing.

**Goal:** Validate registered agent envelopes, maintain an evidence-backed
reputation ledger, and demonstrate the specified attack cases.

**Expected files/areas:**

- `packages/trust/`
- `packages/agents/adapters/` deterministic attack fixtures
- `apps/orchestrator/src/` trust gates and event integration
- `apps/web/src/` attack controls and result/reputation displays

**Acceptance criteria:**

- Invalid or mismatched agent identity is rejected before an artifact is
  accepted.
- Reputation updates are Orchestrator-owned, evidence-backed, bounded, and
  cannot be self-awarded.
- Impersonation, fake-review, and bad-work simulations are reproducible and
  visibly report decisions and score effects.
- Attack demonstrations do not bypass path, TDD, review, or human-integration
  gates.

**Verification commands:**

- `pnpm test -- packages/trust`
- `pnpm test -- packages/agents/adapters`
- `pnpm test -- apps/orchestrator/src`
- `pnpm test -- apps/web/src`
- `pnpm typecheck`

**Depends on:** Phases 1, 3, 4, 5, and 6.

### Phase 8 — Hardening, documentation, and local/hosted presentation

**Status:** Missing.

**Goal:** Make the controlled local demo reproducible, document limitations,
and deploy only the static UI as specified.

**Expected files/areas:**

- `README.md`
- `docs/` demo, architecture, threat-model, and AI-use documentation
- `scripts/dev-local.mjs` and `scripts/reset-demo.mjs`
- Vercel/static UI deployment configuration, if required by deployment
- Existing runner, Orchestrator, and UI security checks

**Acceptance criteria:**

- A fresh checkout can install, start, reset, build, and verify the local demo
  using documented commands.
- The runner remains local and profile-allowlisted; the public UI never
  executes generated code.
- No secrets are committed or placed in client-visible configuration.
- Demo limitations disclose that deterministic agents and local isolation do
  not establish general model quality or production multi-tenant safety.
- Deployment does not automate patch integration or deployment of generated
  application code.

**Verification commands:**

- `pnpm install --frozen-lockfile`
- `pnpm test`
- `pnpm typecheck`
- `pnpm build`
- `pnpm demo:reset`
- `pnpm dev`
- `pnpm build:web` and a static-host deployment smoke check

**Depends on:** Phases 0 through 7.

## Ambiguities and current deviations

- The SDD build plan numbers the sample project as Phase 0 and contracts/UI as
  Phase 1. The sample project is currently missing, but a static-fixture UI
  does not require it. To honor the requested Phase 1-only task, Phase 1 may
  proceed while Phase 0 remains incomplete; Phase 2 and end-to-end phases
  remain gated on the sample repository.
- `docs/04-repository-structure.md` uses `patchpilot/` in its example tree,
  while repository instructions and the current README use TestForge. The
  product name is treated as TestForge; the tree label is illustrative.
- `README.md` still refers to `agent-tdd-sdd/`, but the SDD documents currently
  reside under `docs/`. This roadmap does not silently rewrite that unrelated
  setup documentation.
- The Orchestrator owns test-execution decisions and lifecycle state, while
  the runner owns fixed command resolution and process limits. Implementations
  must keep this boundary: Orchestrator requests a profile run; runner never
  accepts agent-supplied commands.
- The optional model-adapter work in `docs/05-build-plan.md` is post-MVP and
  is not an MVP phase. Deterministic local behavior remains the default.

## Phase 1 execution record

**Status:** In progress; existing contracts were verified before UI changes.

**Baseline checks before implementation:**

- `corepack pnpm test -- packages/contracts/src/index.test.ts apps/web/src/App.test.tsx`
  — passed: 2 test files, 14 tests.
- `corepack pnpm typecheck` — passed.

**Implementation outcome:**

- Reused the existing contracts; no contract schemas or workflow logic were
  rewritten in this phase.
- Added a dashboard page, reusable section/status components, and typed
  static task-manager preview fixtures for the plan, agent roles, batch
  states, TDD stages, evidence, diff, review, and activity.
- Requirement intake is presentational. Run controls and plan generation are
  disabled because no Orchestrator endpoint is implemented.
- Updated the web TypeScript path mapping so fixtures consume shared contract
  types rather than duplicating them.
- Static preview content is identified as illustrative and is not represented
  as a real run or an integrated patch.

**Tests-first evidence:**

- `corepack pnpm test -- apps/web/src/App.test.tsx`
  — expected red before the UI implementation: 6 dashboard tests failed.

**Post-change verification:**

- `corepack pnpm test -- apps/web/src/App.test.tsx packages/contracts/src/index.test.ts`
  — passed: 2 test files, 19 tests.
- `corepack pnpm typecheck` — passed for web, orchestrator, and contracts.
- `corepack pnpm exec tsc -p apps/orchestrator/tsconfig.json` — passed.
- `corepack pnpm exec vite build apps/web --config apps/web/vite.config.ts`
  — passed; Vite emitted the production UI to `dist/web`.
- `corepack pnpm build` — did not complete: its nested `pnpm run typecheck`
  could not find a `pnpm` executable on the current shell PATH. The
  typecheck and both production build steps passed when invoked individually.
- `git diff --check` — passed.

**Deviation/limitation:** The combined root build script was not changed to
work around this shell's missing `pnpm` shim. The README setup uses
`corepack enable` before invoking pnpm commands. No runner, Orchestrator
workflow, sample repository, persistence, integration, or live controls were
implemented. Phase 0 remains incomplete and is still required before
end-to-end workflow phases.
