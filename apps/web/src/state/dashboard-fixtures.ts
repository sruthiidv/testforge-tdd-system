import type {
  ActivityEvent,
  AgentId,
  BatchState,
  ReviewFinding,
  RunPlan,
  StageStatus,
  TestEvidence,
} from "@testforge/contracts";

export const previewRequirement =
  "Create tasks, list tasks, mark a task complete, and reject blank task titles.";

export const previewPlan: RunPlan = {
  runId: "run_preview",
  summary: "A small task utility with validated titles and completion support.",
  assumptions: ["The task collection is held in memory for the demo."],
  batches: [
    {
      batchId: "batch_1",
      title: "Task model and validation",
      goal: "Define a task and reject blank titles.",
      dependsOn: [],
      acceptanceCriteria: ["Tasks have a title and ID.", "Blank titles are rejected."],
      expectedInterfaces: ["Task"],
      allowedTestPaths: ["tests/task.test.ts"],
      allowedProductionPaths: ["src/task.ts"],
      testProfileId: "vitest",
      risk: "low",
    },
    {
      batchId: "batch_2",
      title: "Create and list tasks",
      goal: "Create tasks and return the current collection.",
      dependsOn: ["batch_1"],
      acceptanceCriteria: ["A valid task can be created.", "Tasks can be listed."],
      expectedInterfaces: ["createTask", "listTasks"],
      allowedTestPaths: ["tests/task-store.test.ts"],
      allowedProductionPaths: ["src/task-store.ts"],
      testProfileId: "vitest",
      risk: "low",
    },
    {
      batchId: "batch_3",
      title: "Complete a task",
      goal: "Mark an existing task complete and handle an unknown ID.",
      dependsOn: ["batch_2"],
      acceptanceCriteria: [
        "An existing task can be completed.",
        "Unknown task IDs are handled.",
      ],
      expectedInterfaces: ["completeTask"],
      allowedTestPaths: ["tests/complete-task.test.ts"],
      allowedProductionPaths: ["src/task-store.ts"],
      testProfileId: "vitest",
      risk: "low",
    },
  ],
};

export const previewBatchStates: Array<{
  batchId: string;
  state: BatchState;
}> = [
  { batchId: "batch_1", state: "AWAITING_HUMAN" },
  { batchId: "batch_2", state: "PLANNED" },
  { batchId: "batch_3", state: "BLOCKED_DEPENDENCY" },
];

export const agentPreviews: Array<{
  id: AgentId;
  name: string;
  responsibility: string;
  status: StageStatus;
  capability: string;
}> = [
  {
    id: "test-agent",
    name: "Test Agent",
    responsibility: "Proposes tests before implementation.",
    status: "queued",
    capability: "Can propose changes to assigned test paths only.",
  },
  {
    id: "code-agent",
    name: "Code Agent",
    responsibility: "Proposes implementation against accepted tests.",
    status: "queued",
    capability: "Can propose changes to assigned production paths only.",
  },
  {
    id: "review-agent",
    name: "Review Agent",
    responsibility: "Reviews patches and test evidence.",
    status: "queued",
    capability: "Can return review findings only.",
  },
];

export const tddStages = [
  { label: "Tests generated", complete: true },
  { label: "Valid red check", complete: true },
  { label: "Code generated", complete: true },
  { label: "Green check", complete: true },
  { label: "Review", complete: true },
  { label: "Human approval", complete: false },
];

export const redEvidence: TestEvidence = {
  kind: "red",
  commandProfileId: "vitest",
  exitCode: 1,
  durationMs: 42,
  passed: 0,
  failed: 1,
  skipped: 0,
  stdoutExcerpt: "Expected blank title to be rejected.",
  stderrExcerpt: "",
  classification: "assertion_failure",
};

export const greenEvidence: TestEvidence = {
  kind: "green",
  commandProfileId: "vitest",
  exitCode: 0,
  durationMs: 51,
  passed: 4,
  failed: 0,
  skipped: 0,
  stdoutExcerpt: "4 tests passed.",
  stderrExcerpt: "",
  classification: "pass",
};

export const diffPreview = [
  "diff --git a/src/task-manager.ts b/src/task-manager.ts",
  "+export function createTask(title: string) {",
  "+  if (!title.trim()) throw new Error('Title is required');",
  "+  return { title: title.trim(), completed: false };",
  "+}",
].join("\n");

export const reviewFindings: ReviewFinding[] = [
  {
    findingId: "finding_preview_1",
    severity: "info",
    category: "evidence",
    title: "Integration requires human approval",
    detail:
      "Review is advisory. The Orchestrator must wait for a developer decision before integrating a patch.",
    evidenceRefs: ["review:preview"],
    blocking: false,
  },
];

export const activityPreview: ActivityEvent[] = [
  {
    eventId: "evt_preview_1",
    type: "run.created",
    actor: "developer",
    createdAt: "2026-12-28T09:00:00.000Z",
    runId: "run_preview",
    reason: "Requirement submitted for the demo.",
    artifactRefs: [],
  },
  {
    eventId: "evt_preview_2",
    type: "plan.proposed",
    actor: "orchestrator",
    createdAt: "2026-12-28T09:01:00.000Z",
    runId: "run_preview",
    reason: "Three dependent demo batches were proposed.",
    artifactRefs: ["plan:preview"],
  },
  {
    eventId: "evt_preview_3",
    type: "plan.approved",
    actor: "developer",
    createdAt: "2026-12-28T09:02:00.000Z",
    runId: "run_preview",
    reason: "The preview plan was approved.",
    artifactRefs: ["plan:preview"],
  },
];

export const batchStateLabels: Record<BatchState, string> = {
  PLANNED: "Planned",
  TEST_GENERATING: "Generating tests",
  TESTS_READY: "Tests ready",
  RED_CHECK_RUNNING: "Red check running",
  RED_CONFIRMED: "Red confirmed",
  CODE_GENERATING: "Generating code",
  GREEN_CHECK_RUNNING: "Green check running",
  GREEN_CONFIRMED: "Green confirmed",
  REVIEW_RUNNING: "Review running",
  REVIEWED: "Reviewed",
  AWAITING_HUMAN: "Awaiting human approval",
  APPROVED: "Approved",
  INTEGRATED: "Integrated",
  REJECTED: "Rejected",
  TEST_AGENT_FAILED: "Test Agent failed",
  RED_HARNESS_ERROR: "Red check harness error",
  RED_UNEXPECTED_PASS: "Red check unexpectedly passed",
  CODE_AGENT_FAILED: "Code Agent failed",
  GREEN_FAILED: "Green check failed",
  REVIEW_FAILED: "Review failed",
  BLOCKED_DEPENDENCY: "Blocked by dependency",
  CONFLICT: "Integration conflict",
  STOPPED: "Stopped",
};
