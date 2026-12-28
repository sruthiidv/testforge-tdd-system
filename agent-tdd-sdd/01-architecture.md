# 01 — Architecture

## 1. System objective

Given a natural-language requirement and a configured starter repository, produce a sequence of small, reviewable code batches. For each batch, create tests first, observe the tests fail against the current baseline, generate implementation code, run tests again, and send the changes and evidence to a Review Agent. The system must expose every action and let a human stop, inspect, approve, or reject work.

## 2. Architecture principles

1. **TDD is enforced by state, not by agent promises.** Code generation cannot begin until test artifacts exist and the red-check result is recorded.
2. **Parallelize independent batches.** Tests and implementation for the same batch remain ordered. Different eligible batches may overlap.
3. **Orchestrator owns truth.** Agents propose artifacts and findings; the Orchestrator validates schemas, enforces permissions, runs commands, advances states, and updates reputation.
4. **Changes are bounded.** Each batch has allowed paths, a base commit, acceptance criteria, and a disposable worktree.
5. **Human controls integration.** No automatic merge, deployment, external posting, or real-world action.
6. **Reproducibility over model cleverness.** The local deterministic adapter is the default demo backend. Model use is optional and explicitly logged.

## 3. Logical architecture

```mermaid
flowchart TD
  UI[Web UI] --> API[Orchestrator API]
  API --> PLAN[Planner]
  API --> QUEUE[Batch Scheduler]
  QUEUE --> TEST[Test Agent Service]
  QUEUE --> CODE[Code Agent Service]
  QUEUE --> REVIEW[Review Agent Service]
  API --> RUNNER[Sandboxed Test Runner]
  API --> REPO[Workspace and Git Worktrees]
  API --> STORE[Run Store and Event Log]
  TEST --> QUEUE
  CODE --> QUEUE
  REVIEW --> QUEUE
  RUNNER --> STORE
  REPO --> STORE
```

For the MVP these boxes can be modules in one Node process. Keep interfaces service-like so they can be split into processes later. Do not deploy model-agent workers separately in the first milestone.

## 4. Components and ownership

### 4.1 Web UI

Responsibilities: submit requirement; show plan and batch graph; display agent status; show diffs and test output; expose pause, stop, retry, approve, and reject controls; display event and reputation ledgers. The UI never runs shell commands and never holds provider secrets.

### 4.2 Orchestrator API

Responsibilities: validate requests; create run and batch IDs; load repository context; call planner; persist state transitions; dispatch work; enforce agent capability and path permissions; run tests using the fixed runner; collect outputs; gate integration on review and human approval.

### 4.3 Planner (Orchestrator-owned capability)

Transforms the requirement into a plan of batches. Each batch must declare goal, dependencies, acceptance criteria, expected interfaces, allowed paths, and a risk level. The planner must not silently invent requirements. Ambiguities become explicit assumptions or questions. For an MVP, use a rule/template planner or a model-backed planner that returns schema-validated JSON.

### 4.4 Test Agent Service

Input: requirement, batch plan, current repository snapshot, existing public interfaces, test framework, allowed test paths. Output: test-file patch, coverage map linking each acceptance criterion to tests, and assumptions. It may edit only test paths assigned to the batch. It cannot run arbitrary commands or edit production files.

### 4.5 Code Agent Service

Input: requirement, batch plan, generated tests, red-check output, repository snapshot, allowed production paths. Output: production patch and implementation summary. It cannot modify tests, runner configuration, workflow state, or files outside allowed paths. It cannot claim success; the Orchestrator runs the test suite.

### 4.6 Review Agent Service

Input: requirement, plan, test and code diffs, changed paths, red/green test evidence, static checks, prior review history. Output: findings with severity and file/line references; verdict `approve`, `request_changes`, or `needs_human_review`. It cannot apply changes or mark a batch integrated.

### 4.7 Batch scheduler

Schedules eligible work. Dependencies must be satisfied before a batch starts. It enforces concurrency limits, path isolation, one active writer per worktree, and resource limits. Initial MVP can use concurrency 1. Next milestone can use up to 3 independent stages/batches.

### 4.8 Workspace and Git worktrees

Every batch uses a dedicated temporary worktree from a recorded base commit. Patches are applied only after path validation. An approved batch is presented for human merge or merged to an integration branch after explicit approval. Conflicts stop the pipeline and require a person.

### 4.9 Test runner

Runs only configured commands from a repository profile, e.g. `npm test -- --run`. It runs with a timeout, bounded output, no network, no inherited secrets, and a temporary working directory. MVP should use local disposable sample repositories. Never execute arbitrary commands returned by an agent.

### 4.10 Run store and event log

Stores requirements, plan versions, batch states, patches, test evidence, review findings, human decisions, model/adapter metadata, and reputation ledger. MVP can use SQLite. Event log is append-only from the application perspective.

## 5. TDD and parallel scheduling

### Per-batch serial dependency

`plan → tests generated → red check → code generated → green check → review → human integration decision`.

Code for batch N must consume the exact test artifact and repository snapshot produced by the red check. This prevents ambiguous races.

### Cross-batch overlap

The scheduler may overlap stages only when batch dependencies and file isolation allow it. Example:

- Batch 1 code generation runs in worktree 1.
- Batch 2 test generation runs from the integration snapshot plus declared interfaces.
- Review Agent reviews batch 1 only after batch 1 code and green-check evidence exist.

If batch 2 depends on batch 1 implementation, its code stage must wait for batch 1 integration. Its tests may be drafted earlier only if interfaces are stable and the batch is explicitly marked as speculative; otherwise keep it queued.

### Resource limits

MVP: one run at a time, one active code writer, max three workers total, configurable command timeout, max patch size, max logs. Avoid model calls in parallel if access is rate limited.

## 6. Data flow

1. UI submits requirement and repository profile.
2. Orchestrator creates `runId`, records initial commit, and requests a plan.
3. Orchestrator validates plan schema and displays it for user approval.
4. For each eligible batch, create isolated worktree and `batchId`.
5. Test Agent writes tests; Orchestrator validates patch and allowed paths.
6. Runner runs tests on baseline + tests. Expected state: failing due to missing behavior. If tests fail for syntax/setup reasons, route back to Test Agent; do not treat as a valid red signal.
7. Code Agent receives the exact tests and red output and writes implementation.
8. Runner reruns targeted tests and existing regression tests.
9. Review Agent reviews evidence and diffs.
10. Orchestrator presents results; human approves, rejects, or requests changes.
11. Approved patch is integrated; downstream dependent batches become eligible.

## 7. Trust, permissions, and attack handling

### Identity

Each agent service has a registered ID and signing key. For MVP, process identity may be a configured local key; do not claim distributed cryptographic identity guarantees. Every response includes agent ID, task/batch ID, artifact digest, and timestamp. Orchestrator validates registered identity and schema.

### Capabilities

- Test Agent: read source; write assigned test files only.
- Code Agent: read tests and source; write assigned production files only.
- Review Agent: read artifacts/evidence; write review result only.
- Orchestrator: controls scheduling, runner, state, storage, integration.

### Attack cases

- **Impersonation:** response claims a registered agent ID but has mismatched identity credential; reject before accepting artifact.
- **Fake reviews:** review reputation changes require a completed, independently verified batch; reviewers cannot rate themselves; cap weight per run and reviewer.
- **Bad work:** deliberately broken implementation, deleted assertion, unsupported review claim, or false pass claim. Orchestrator’s runner evidence is authoritative; immutable test diff and path restrictions prevent the Code Agent from weakening tests.

### Reputation

Reputation is secondary to quality gates. Update only after human decision or verified outcome. Store reason and evidence reference. Cap each event and total score. Never allow one agent to directly change another agent’s score.

## 8. Deployment and free-cost posture

Recommended MVP: Vercel hosts the React/Vite static UI; local Node orchestrator and test runner execute on the developer machine for the demo. A hosted UI must not execute arbitrary generated code. Vercel Hobby currently supports frontend deployment with usage caps; do not depend on paid model calls or hosted code execution for the core demo. Optional remote backend is a later phase and requires an isolated runner design.

## 9. Failure modes and recovery

- Agent timeout: mark stage timed out; preserve partial logs; allow retry with same input digest.
- Invalid schema: reject response and ask the same agent to repair once; then surface for human review.
- Patch outside allowed files: reject patch; do not apply it.
- Red check passes: tests may not express new behavior; return to Test Agent/review requirement alignment.
- Red check fails from harness issue: label `harness_error`, not red success.
- Green check fails: send failure output and patch back to Code Agent, bounded retry count.
- Review finds blocking issue: route to responsible agent; require all checks to rerun after changes.
- Merge conflict: stop downstream integration; human resolves conflict.
- User stops run: cancel queued work, signal active workers, preserve state and artifacts.
