# 05 — Build Plan

## Delivery strategy

Build a useful single-batch TDD loop first, then add scheduling, isolation, attack simulations, and deployment. Use deterministic agents initially. This avoids spending the hackathon debugging model behavior, credentials, and rate limits.

## Phase 0 — Scope and sample repo

**Build:** choose TypeScript + Vitest; create the task-manager sample repo; define a repository profile with test command ID `vitest` and allowed roots.

**Done when:** the sample repo runs its baseline tests and contains no real secrets or external data.

## Phase 1 — Contracts and UI shell

**Build:** shared types and Zod schemas for run, plan, batch, patch, evidence, review, and events. Add the web shell: requirement form, plan view, batch board, agent cards, activity log, diff and test panels.

**Done when:** UI can render static fixture data for all planned states.

## Phase 2 — Orchestrator single-batch workflow

**Build:** `createRun`, plan approval, batch state machine, event log, pause/stop handling. Use a static planner first.

**Done when:** one requirement becomes one batch and invalid state transitions are rejected.

## Phase 3 — Test-first generation

**Build:** deterministic Test Agent for sample tasks; patch validation; apply test patch in temporary worktree; run baseline plus new tests; classify red result.

**Done when:** tests are visibly created before production code and produce a valid assertion failure. Harness failures are not treated as TDD red.

## Phase 4 — Code generation and green check

**Build:** deterministic Code Agent implementing the sample; path restrictions; fixed test runner profile; timeout and bounded logs; rerun targeted and regression tests.

**Done when:** a successful run shows red then green evidence, and deliberately bad code shows green failure.

## Phase 5 — Review and human gate

**Build:** deterministic Review Agent; finding display with severity, path, line, evidence; human approve/reject/request-changes actions; integration only after approval.

**Done when:** blocking review or failed tests prevent integration; approval is logged.

## Phase 6 — Multi-batch scheduling and parallelism

**Build:** planner output with 2–4 batches; dependency graph; scheduler concurrency setting; isolated worktree per batch. Demonstrate Test Agent on Batch 2 while Code Agent works on independent Batch 1; Review Agent reviews Batch 1 after green evidence.

**Done when:** UI visibly shows overlapping independent stages, while no Code Agent starts before its own batch reaches `RED_CONFIRMED`. Dependent code waits for dependency integration.

## Phase 7 — Trust and attacks

**Build:** registered agent identities, output envelope validation, reputation ledger, reproducible attack fixtures.

**Done when:** impersonation is rejected, unqualified fake reviews have no effect, and injected bad work is caught by test/review gates. Results and score changes appear in event log.

## Phase 8 — Hardening and presentation

**Build:** reset demo, polished statuses, errors, README, architecture graphic, demo script, AI-use log. Deploy the static UI to Vercel; keep the runner local.

**Done when:** a fresh clone can start the demo using documented commands, and the public UI makes no attempt to execute arbitrary code.

## Suggested hackathon cut line

Must have: one batch complete TDD cycle, three agent identities, visible red/green evidence, review findings, human gate, all three attack simulations, README. If time is short, parallelize two independent batches using deterministic delays and isolated mock workspaces; do not fake TDD order within a batch.

## Local developer commands (proposed)

```bash
pnpm install
pnpm dev                 # web + local orchestrator
pnpm demo:reset          # restore sample repo and run data
pnpm build
```

The runner command must be selected from a repository profile. The agent must not provide a command string.

## Optional model phase (after MVP)

Add model adapters behind the same contracts. Configure endpoint/model on the server side, redact secrets, bound context and output size, store provider/model/version in run metadata, and keep deterministic fallback fixtures. Measure model outputs against the same schema, patch, tests, and review gates.
