import { z } from "zod";

const NonEmptyStringSchema = z.string().trim().min(1);
const StringListSchema = z.array(z.string());
const DigestSchema = z.string().regex(/^[a-f\d]{64}$/i);

export const AgentIdSchema = z.enum([
  "test-agent",
  "code-agent",
  "review-agent",
]);
export type AgentId = z.infer<typeof AgentIdSchema>;

export const StageStatusSchema = z.enum([
  "queued",
  "running",
  "succeeded",
  "failed",
  "cancelled",
]);
export type StageStatus = z.infer<typeof StageStatusSchema>;

export const SeveritySchema = z.enum([
  "info",
  "low",
  "medium",
  "high",
  "critical",
]);
export type Severity = z.infer<typeof SeveritySchema>;

export const RequirementInputSchema = z
  .object({
    text: NonEmptyStringSchema,
    repoProfileId: NonEmptyStringSchema,
    baseRef: NonEmptyStringSchema,
    constraints: StringListSchema,
  })
  .strict();
export type RequirementInput = z.infer<typeof RequirementInputSchema>;

export const BatchPlanSchema = z
  .object({
    batchId: NonEmptyStringSchema,
    title: NonEmptyStringSchema,
    goal: NonEmptyStringSchema,
    dependsOn: z.array(NonEmptyStringSchema),
    acceptanceCriteria: z.array(NonEmptyStringSchema).min(1),
    expectedInterfaces: StringListSchema,
    allowedTestPaths: z.array(NonEmptyStringSchema),
    allowedProductionPaths: z.array(NonEmptyStringSchema),
    testProfileId: NonEmptyStringSchema,
    risk: z.enum(["low", "medium", "high"]),
  })
  .strict();
export type BatchPlan = z.infer<typeof BatchPlanSchema>;

export const RunPlanSchema = z
  .object({
    runId: NonEmptyStringSchema,
    summary: NonEmptyStringSchema,
    assumptions: StringListSchema,
    batches: z.array(BatchPlanSchema).min(1),
  })
  .strict()
  .superRefine((plan, context) => {
    const batchIds = new Set<string>();

    for (const [index, batch] of plan.batches.entries()) {
      if (batchIds.has(batch.batchId)) {
        context.addIssue({
          code: "custom",
          path: ["batches", index, "batchId"],
          message: `Duplicate batchId: ${batch.batchId}`,
        });
      }
      batchIds.add(batch.batchId);
    }

    for (const [index, batch] of plan.batches.entries()) {
      for (const dependency of batch.dependsOn) {
        if (!batchIds.has(dependency)) {
          context.addIssue({
            code: "custom",
            path: ["batches", index, "dependsOn"],
            message: `Unknown dependency: ${dependency}`,
          });
        } else if (dependency === batch.batchId) {
          context.addIssue({
            code: "custom",
            path: ["batches", index, "dependsOn"],
            message: "A batch cannot depend on itself",
          });
        }
      }
    }
  });
export type RunPlan = z.infer<typeof RunPlanSchema>;

export interface AgentEnvelope<TPayload> {
  schemaVersion: "1.0";
  runId: string;
  batchId: string;
  correlationId: string;
  agentId: AgentId;
  inputDigest: string;
  createdAt: string;
  resultDigest: string;
  payload: TPayload;
}

export function createAgentEnvelopeSchema<TPayload extends z.ZodType>(
  payloadSchema: TPayload,
) {
  return z
    .object({
      schemaVersion: z.literal("1.0"),
      runId: NonEmptyStringSchema,
      batchId: NonEmptyStringSchema,
      correlationId: NonEmptyStringSchema,
      agentId: AgentIdSchema,
      inputDigest: DigestSchema,
      createdAt: z.iso.datetime(),
      resultDigest: DigestSchema,
      payload: payloadSchema,
    })
    .strict();
}

export const FilePatchSchema = z
  .object({
    path: NonEmptyStringSchema,
    operation: z.enum(["add", "modify", "delete"]),
    unifiedDiff: NonEmptyStringSchema,
    sha256: DigestSchema,
  })
  .strict();
export type FilePatch = z.infer<typeof FilePatchSchema>;

export const TestEvidenceSchema = z
  .object({
    kind: z.enum(["red", "green", "regression"]),
    commandProfileId: NonEmptyStringSchema,
    exitCode: z.number().int().nonnegative(),
    durationMs: z.number().int().nonnegative(),
    passed: z.number().int().nonnegative(),
    failed: z.number().int().nonnegative(),
    skipped: z.number().int().nonnegative(),
    stdoutExcerpt: z.string(),
    stderrExcerpt: z.string(),
    classification: z.enum([
      "assertion_failure",
      "pass",
      "harness_error",
      "timeout",
      "runner_error",
    ]),
  })
  .strict()
  .superRefine((evidence, context) => {
    if (
      evidence.classification === "assertion_failure" &&
      (evidence.exitCode === 0 || evidence.failed < 1)
    ) {
      context.addIssue({
        code: "custom",
        path: ["classification"],
        message:
          "Assertion failure evidence requires a non-zero exit code and at least one failed assertion",
      });
    }
    if (evidence.classification === "pass" && evidence.exitCode !== 0) {
      context.addIssue({
        code: "custom",
        path: ["exitCode"],
        message: "Passing evidence must have exit code 0",
      });
    }
  });
export type TestEvidence = z.infer<typeof TestEvidenceSchema>;

export const ValidRedEvidenceSchema = TestEvidenceSchema.superRefine(
  (evidence, context) => {
    if (evidence.kind !== "red") {
      context.addIssue({
        code: "custom",
        path: ["kind"],
        message: "A red check must have kind 'red'",
      });
    }
    if (evidence.classification !== "assertion_failure") {
      context.addIssue({
        code: "custom",
        path: ["classification"],
        message: "A red check must be an assertion failure",
      });
    }
    if (evidence.failed < 1) {
      context.addIssue({
        code: "custom",
        path: ["failed"],
        message: "A valid red check must include a failing assertion",
      });
    }
    if (evidence.exitCode === 0) {
      context.addIssue({
        code: "custom",
        path: ["exitCode"],
        message: "A valid red check must exit non-zero",
      });
    }
  },
);

export const CodeGenerationGateSchema = z
  .object({
    testPatches: z.array(FilePatchSchema).min(1),
    redEvidence: ValidRedEvidenceSchema,
  })
  .strict();
export type CodeGenerationGateInput = z.infer<
  typeof CodeGenerationGateSchema
>;

export function canStartCodeGeneration(input: unknown): boolean {
  return CodeGenerationGateSchema.safeParse(input).success;
}

export function assertCodeGenerationAllowed(input: unknown): void {
  const result = CodeGenerationGateSchema.safeParse(input);
  if (!result.success) {
    const details = result.error.issues
      .map((issue) => {
        const path = issue.path.join(".");
        return `${path ? `${path}: ` : ""}${issue.message}`;
      })
      .join("; ");
    throw new Error(`Code generation is blocked: ${details}`);
  }
}

export const BatchStateSchema = z.enum([
  "PLANNED",
  "TEST_GENERATING",
  "TESTS_READY",
  "RED_CHECK_RUNNING",
  "RED_CONFIRMED",
  "CODE_GENERATING",
  "GREEN_CHECK_RUNNING",
  "GREEN_CONFIRMED",
  "REVIEW_RUNNING",
  "REVIEWED",
  "AWAITING_HUMAN",
  "APPROVED",
  "INTEGRATED",
  "REJECTED",
  "TEST_AGENT_FAILED",
  "RED_HARNESS_ERROR",
  "RED_UNEXPECTED_PASS",
  "CODE_AGENT_FAILED",
  "GREEN_FAILED",
  "REVIEW_FAILED",
  "BLOCKED_DEPENDENCY",
  "CONFLICT",
  "STOPPED",
]);
export type BatchState = z.infer<typeof BatchStateSchema>;

export const ALLOWED_BATCH_TRANSITIONS = {
  PLANNED: ["TEST_GENERATING", "BLOCKED_DEPENDENCY", "STOPPED"],
  TEST_GENERATING: ["TESTS_READY", "TEST_AGENT_FAILED", "STOPPED"],
  TESTS_READY: ["RED_CHECK_RUNNING", "STOPPED"],
  RED_CHECK_RUNNING: [
    "RED_CONFIRMED",
    "RED_HARNESS_ERROR",
    "RED_UNEXPECTED_PASS",
    "STOPPED",
  ],
  RED_CONFIRMED: ["CODE_GENERATING", "STOPPED"],
  CODE_GENERATING: ["GREEN_CHECK_RUNNING", "CODE_AGENT_FAILED", "STOPPED"],
  GREEN_CHECK_RUNNING: ["GREEN_CONFIRMED", "GREEN_FAILED", "STOPPED"],
  GREEN_CONFIRMED: ["REVIEW_RUNNING", "STOPPED"],
  REVIEW_RUNNING: ["REVIEWED", "REVIEW_FAILED", "STOPPED"],
  REVIEWED: ["AWAITING_HUMAN", "STOPPED"],
  AWAITING_HUMAN: ["APPROVED", "REJECTED", "STOPPED"],
  APPROVED: ["INTEGRATED", "CONFLICT", "STOPPED"],
  INTEGRATED: [],
  REJECTED: [],
  TEST_AGENT_FAILED: [],
  RED_HARNESS_ERROR: [],
  RED_UNEXPECTED_PASS: [],
  CODE_AGENT_FAILED: [],
  GREEN_FAILED: [],
  REVIEW_FAILED: [],
  BLOCKED_DEPENDENCY: ["PLANNED", "STOPPED"],
  CONFLICT: [],
  STOPPED: [],
} as const satisfies Record<BatchState, readonly BatchState[]>;

export function canTransitionBatch(
  from: BatchState,
  to: BatchState,
): boolean {
  if (!BatchStateSchema.safeParse(from).success) {
    return false;
  }
  if (!BatchStateSchema.safeParse(to).success) {
    return false;
  }

  const allowedTargets: readonly BatchState[] = ALLOWED_BATCH_TRANSITIONS[from];
  return allowedTargets.includes(to);
}

export function assertBatchTransition(
  from: BatchState,
  to: BatchState,
  codeGenerationInput?: unknown,
): void {
  if (!canTransitionBatch(from, to)) {
    throw new Error(`Invalid batch transition: ${from} -> ${to}`);
  }

  if (to === "RED_CONFIRMED") {
    assertCodeGenerationAllowed(codeGenerationInput);
  }
  if (to === "CODE_GENERATING") {
    assertCodeGenerationAllowed(codeGenerationInput);
  }
}

export const ReviewFindingSchema = z
  .object({
    findingId: NonEmptyStringSchema,
    severity: SeveritySchema,
    category: z.enum([
      "correctness",
      "test_quality",
      "scope",
      "security",
      "maintainability",
      "evidence",
    ]),
    title: NonEmptyStringSchema,
    detail: NonEmptyStringSchema,
    path: NonEmptyStringSchema.optional(),
    line: z.number().int().positive().optional(),
    evidenceRefs: z.array(NonEmptyStringSchema),
    blocking: z.boolean(),
  })
  .strict();
export type ReviewFinding = z.infer<typeof ReviewFindingSchema>;

const RepositorySnapshotSchema = z
  .object({
    baseCommit: NonEmptyStringSchema,
    files: z.array(
      z
        .object({
          path: NonEmptyStringSchema,
          content: z.string(),
        })
        .strict(),
    ),
  })
  .strict();

export const TestAgentInputSchema = z
  .object({
    requirement: RequirementInputSchema,
    batch: BatchPlanSchema,
    repoSnapshot: RepositorySnapshotSchema,
    framework: z
      .object({
        id: NonEmptyStringSchema,
        conventions: StringListSchema,
      })
      .strict(),
  })
  .strict();
export type TestAgentInput = z.infer<typeof TestAgentInputSchema>;

export const TestAgentOutputSchema = z
  .object({
    patches: z.array(FilePatchSchema).min(1),
    criterionCoverage: z.array(
      z
        .object({
          criterion: NonEmptyStringSchema,
          testNames: z.array(NonEmptyStringSchema),
        })
        .strict(),
    ),
    assumptions: StringListSchema,
    unresolvedQuestions: StringListSchema,
  })
  .strict();
export type TestAgentOutput = z.infer<typeof TestAgentOutputSchema>;

export const CodeAgentInputSchema = z
  .object({
    requirement: RequirementInputSchema,
    batch: BatchPlanSchema,
    repoSnapshot: RepositorySnapshotSchema,
    testPatches: z.array(FilePatchSchema).min(1),
    redEvidence: ValidRedEvidenceSchema,
  })
  .strict();
export type CodeAgentInput = z.infer<typeof CodeAgentInputSchema>;

export const CodeAgentOutputSchema = z
  .object({
    patches: z.array(FilePatchSchema).min(1),
    summary: NonEmptyStringSchema,
    assumptions: StringListSchema,
  })
  .strict();
export type CodeAgentOutput = z.infer<typeof CodeAgentOutputSchema>;

export const ReviewAgentInputSchema = z
  .object({
    requirement: RequirementInputSchema,
    batch: BatchPlanSchema,
    testPatches: z.array(FilePatchSchema),
    codePatches: z.array(FilePatchSchema),
    redEvidence: ValidRedEvidenceSchema,
    greenEvidence: TestEvidenceSchema,
    changedFiles: z.array(
      z
        .object({
          path: NonEmptyStringSchema,
          diff: z.string(),
        })
        .strict(),
    ),
  })
  .strict();
export type ReviewAgentInput = z.infer<typeof ReviewAgentInputSchema>;

export const ReviewAgentOutputSchema = z
  .object({
    verdict: z.enum(["approve", "request_changes", "needs_human_review"]),
    findings: z.array(ReviewFindingSchema),
    summary: NonEmptyStringSchema,
  })
  .strict();
export type ReviewAgentOutput = z.infer<typeof ReviewAgentOutputSchema>;

export const ActivityEventTypeSchema = z.enum([
  "run.created",
  "plan.proposed",
  "plan.approved",
  "batch.stage.started",
  "artifact.accepted",
  "runner.completed",
  "review.completed",
  "human.decision",
  "batch.integrated",
  "attack.executed",
  "reputation.changed",
]);
export type ActivityEventType = z.infer<typeof ActivityEventTypeSchema>;

export const ActivityEventSchema = z
  .object({
    eventId: NonEmptyStringSchema,
    type: ActivityEventTypeSchema,
    actor: z.union([AgentIdSchema, z.enum(["developer", "orchestrator"])]),
    createdAt: z.iso.datetime(),
    runId: NonEmptyStringSchema,
    batchId: NonEmptyStringSchema.optional(),
    reason: NonEmptyStringSchema,
    artifactRefs: z.array(NonEmptyStringSchema),
  })
  .strict();
export type ActivityEvent = z.infer<typeof ActivityEventSchema>;

export const ReputationEntrySchema = z
  .object({
    entryId: NonEmptyStringSchema,
    agentId: AgentIdSchema,
    runId: NonEmptyStringSchema,
    batchId: NonEmptyStringSchema,
    delta: z.number().int(),
    reason: NonEmptyStringSchema,
    evidenceRefs: z.array(NonEmptyStringSchema),
    createdAt: z.iso.datetime(),
  })
  .strict();
export type ReputationEntry = z.infer<typeof ReputationEntrySchema>;
