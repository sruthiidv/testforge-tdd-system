# 03 — Contracts, Schemas, and State

## Shared identifiers and envelope

Every request/response carries `runId`, `batchId`, `correlationId`, and `schemaVersion`. Agent results also carry `agentId`, `inputDigest`, `createdAt`, and `resultDigest`.

```ts
export type AgentId = "test-agent" | "code-agent" | "review-agent";
export type StageStatus = "queued" | "running" | "succeeded" | "failed" | "cancelled";
export type Severity = "info" | "low" | "medium" | "high" | "critical";

export interface AgentEnvelope<T> {
  schemaVersion: "1.0";
  runId: string;
  batchId: string;
  correlationId: string;
  agentId: AgentId;
  inputDigest: string;
  createdAt: string;
  resultDigest: string;
  payload: T;
}
```

Digests make artifacts traceable; they do not alone prove that content is correct.

## Core domain types

```ts
export interface RequirementInput {
  text: string;
  repoProfileId: string;
  baseRef: string;
  constraints: string[];
}

export interface BatchPlan {
  batchId: string;
  title: string;
  goal: string;
  dependsOn: string[];
  acceptanceCriteria: string[];
  expectedInterfaces: string[];
  allowedTestPaths: string[];
  allowedProductionPaths: string[];
  testProfileId: string;
  risk: "low" | "medium" | "high";
}

export interface RunPlan {
  runId: string;
  summary: string;
  assumptions: string[];
  batches: BatchPlan[];
}

export interface FilePatch {
  path: string;
  operation: "add" | "modify" | "delete";
  unifiedDiff: string;
  sha256: string;
}

export interface TestEvidence {
  kind: "red" | "green" | "regression";
  commandProfileId: string;
  exitCode: number;
  durationMs: number;
  passed: number;
  failed: number;
  skipped: number;
  stdoutExcerpt: string;
  stderrExcerpt: string;
  classification: "assertion_failure" | "pass" | "harness_error" | "timeout" | "runner_error";
}

export interface ReviewFinding {
  findingId: string;
  severity: Severity;
  category: "correctness" | "test_quality" | "scope" | "security" | "maintainability" | "evidence";
  title: string;
  detail: string;
  path?: string;
  line?: number;
  evidenceRefs: string[];
  blocking: boolean;
}
```

## Agent contracts

### Test Agent

```ts
export interface TestAgentInput {
  requirement: RequirementInput;
  batch: BatchPlan;
  repoSnapshot: { baseCommit: string; files: Array<{ path: string; content: string }> };
  framework: { id: string; conventions: string[] };
}
export interface TestAgentOutput {
  patches: FilePatch[]; // test paths only
  criterionCoverage: Array<{ criterion: string; testNames: string[] }>;
  assumptions: string[];
  unresolvedQuestions: string[];
}
```

### Code Agent

```ts
export interface CodeAgentInput {
  requirement: RequirementInput;
  batch: BatchPlan;
  repoSnapshot: { baseCommit: string; files: Array<{ path: string; content: string }> };
  testPatches: FilePatch[];
  redEvidence: TestEvidence;
}
export interface CodeAgentOutput {
  patches: FilePatch[]; // production paths only
  summary: string;
  assumptions: string[];
}
```

### Review Agent

```ts
export interface ReviewAgentInput {
  requirement: RequirementInput;
  batch: BatchPlan;
  testPatches: FilePatch[];
  codePatches: FilePatch[];
  redEvidence: TestEvidence;
  greenEvidence: TestEvidence;
  changedFiles: Array<{ path: string; diff: string }>;
}
export interface ReviewAgentOutput {
  verdict: "approve" | "request_changes" | "needs_human_review";
  findings: ReviewFinding[];
  summary: string;
}
```

Review Agent verdict is advisory. The Orchestrator applies deterministic gates: valid schemas, allowed paths, green test evidence, no blocking finding, and human approval are all required for integration.

## Orchestrator service API (local MVP)

- `POST /api/runs` — create a run from requirement and repo profile.
- `GET /api/runs/:runId` — return plan, batches, artifacts, and current statuses.
- `POST /api/runs/:runId/plan/approve` — approve or reject plan.
- `POST /api/runs/:runId/pause` — pause dispatch.
- `POST /api/runs/:runId/stop` — stop queued work and signal active workers.
- `POST /api/batches/:batchId/retry` — retry a failed stage with preserved inputs.
- `POST /api/batches/:batchId/decision` — human approve/reject/request changes.
- `GET /api/runs/:runId/events` — event stream or polling endpoint for activity updates.

Use local auth/session protections if the backend is exposed beyond localhost. The MVP should bind to localhost for runner operations.

## Batch state machine

```text
PLANNED
  → TEST_GENERATING
  → TESTS_READY
  → RED_CHECK_RUNNING
  → RED_CONFIRMED
  → CODE_GENERATING
  → GREEN_CHECK_RUNNING
  → GREEN_CONFIRMED
  → REVIEW_RUNNING
  → REVIEWED
  → AWAITING_HUMAN
  → APPROVED → INTEGRATED
             ↘ REJECTED
```

Failure states: `TEST_AGENT_FAILED`, `RED_HARNESS_ERROR`, `RED_UNEXPECTED_PASS`, `CODE_AGENT_FAILED`, `GREEN_FAILED`, `REVIEW_FAILED`, `BLOCKED_DEPENDENCY`, `CONFLICT`, `STOPPED`.

Allowed transitions must be checked centrally. A retry creates a new attempt number and keeps the previous attempt in history.

## Red/green classification

- `assertion_failure`: at least one relevant assertion fails because behavior is missing; acceptable red signal.
- `harness_error`: compilation, import, test discovery, or setup fails; not acceptable as red evidence.
- `pass`: all targeted tests pass; unexpected in red phase unless plan explicitly says baseline behavior already exists.
- `timeout`/`runner_error`: no TDD conclusion; retry or human review.

## Scheduler rules

A batch is eligible for Test Agent when all dependencies needed for its interface context are satisfied. A batch is eligible for Code Agent only after `RED_CONFIRMED`. A batch is eligible for Review Agent only after valid green evidence exists. Parallel jobs must use separate worktrees. No two writers may share a worktree. Integration is serialized.

## Events

Append event types such as `run.created`, `plan.proposed`, `plan.approved`, `batch.stage.started`, `artifact.accepted`, `runner.completed`, `review.completed`, `human.decision`, `batch.integrated`, `attack.executed`, `reputation.changed`. Events include actor, time, run/batch IDs, reason, and artifact references.

## Reputation ledger

```ts
export interface ReputationEntry {
  entryId: string;
  agentId: AgentId;
  runId: string;
  batchId: string;
  delta: number;
  reason: string;
  evidenceRefs: string[];
  createdAt: string;
}
```

Suggested demo weights: accepted TDD batch +3; verified blocking defect caught +2; out-of-scope patch −5; impersonation attempt −15; fake review rejected +0. Keep reputation informational and cap between 0 and 100.

## Idempotency and retry

Stage calls include attempt number and input digest. Repeating the same request with the same idempotency key returns the prior result. A changed input digest creates a new attempt. Retried code must receive the newest accepted tests and exact failing evidence.
