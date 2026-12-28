import { describe, expect, it } from "vitest";
import { z } from "zod";
import {
  ActivityEventSchema,
  AgentIdSchema,
  assertBatchTransition,
  BatchPlanSchema,
  canStartCodeGeneration,
  canTransitionBatch,
  CodeAgentInputSchema,
  CodeGenerationGateSchema,
  createAgentEnvelopeSchema,
  FilePatchSchema,
  RequirementInputSchema,
  ReviewFindingSchema,
  ReviewAgentOutputSchema,
  RunPlanSchema,
  TestEvidenceSchema,
  ValidRedEvidenceSchema,
  type BatchPlan,
  type TestEvidence,
} from "./index";

const patch = {
  path: "tests/task.test.ts",
  operation: "add" as const,
  unifiedDiff: "@@ -0,0 +1 @@\n+expect(task.title).toBe('Task')",
  sha256: "a".repeat(64),
};

const batch: BatchPlan = {
  batchId: "batch_1",
  title: "Task validation",
  goal: "Reject blank titles",
  dependsOn: [],
  acceptanceCriteria: ["Blank titles are rejected"],
  expectedInterfaces: [],
  allowedTestPaths: ["tests/**"],
  allowedProductionPaths: ["src/**"],
  testProfileId: "vitest",
  risk: "low",
};

const redEvidence: TestEvidence = {
  kind: "red",
  commandProfileId: "vitest",
  exitCode: 1,
  durationMs: 35,
  passed: 0,
  failed: 1,
  skipped: 0,
  stdoutExcerpt: "Expected behavior is missing",
  stderrExcerpt: "",
  classification: "assertion_failure",
};

describe("shared schemas", () => {
  it("accepts valid requirement and batch plans and rejects invalid inputs", () => {
    const requirement = {
      text: "Reject blank task titles",
      repoProfileId: "task-manager",
      baseRef: "main",
      constraints: [],
    };
    expect(RequirementInputSchema.safeParse(requirement).success).toBe(true);
    expect(
      RequirementInputSchema.safeParse({ ...requirement, text: " " }).success,
    ).toBe(false);

    expect(BatchPlanSchema.safeParse(batch).success).toBe(true);
    expect(
      BatchPlanSchema.safeParse({
        ...batch,
        acceptanceCriteria: [],
      }).success,
    ).toBe(false);
  });

  it("rejects duplicate batches and unknown dependencies", () => {
    const plan = {
      runId: "run_1",
      summary: "Task work",
      assumptions: [],
      batches: [batch, { ...batch, batchId: "batch_2", dependsOn: ["unknown"] }],
    };

    expect(RunPlanSchema.safeParse(plan).success).toBe(false);
    expect(
      RunPlanSchema.safeParse({ ...plan, batches: [batch, batch] }).success,
    ).toBe(false);
    expect(
      RunPlanSchema.safeParse({ ...plan, batches: [batch] }).success,
    ).toBe(true);
  });

  it("validates generic agent envelopes and rejects invalid metadata", () => {
    const envelopeSchema = createAgentEnvelopeSchema(
      z.object({ accepted: z.boolean() }),
    );
    const envelope = {
      schemaVersion: "1.0",
      runId: "run_1",
      batchId: "batch_1",
      correlationId: "correlation_1",
      agentId: "test-agent",
      inputDigest: "a".repeat(64),
      createdAt: "2026-12-28T00:00:00.000Z",
      resultDigest: "b".repeat(64),
      payload: { accepted: true },
    };

    expect(envelopeSchema.safeParse(envelope).success).toBe(true);
    expect(
      envelopeSchema.safeParse({ ...envelope, schemaVersion: "2.0" }).success,
    ).toBe(false);
    expect(AgentIdSchema.safeParse("unknown-agent").success).toBe(false);
  });

  it("validates file patches and test evidence", () => {
    expect(FilePatchSchema.safeParse(patch).success).toBe(true);
    expect(
      FilePatchSchema.safeParse({ ...patch, sha256: "not-a-digest" }).success,
    ).toBe(false);
    expect(TestEvidenceSchema.safeParse(redEvidence).success).toBe(true);
    expect(
      TestEvidenceSchema.safeParse({ ...redEvidence, durationMs: -1 }).success,
    ).toBe(false);
  });

  it("validates review findings, review outputs, and activity events", () => {
    const finding = {
      findingId: "finding_1",
      severity: "high",
      category: "correctness",
      title: "Missing validation",
      detail: "The implementation accepts blank titles.",
      path: "src/task.ts",
      line: 12,
      evidenceRefs: ["test:blank-title"],
      blocking: true,
    };
    expect(ReviewFindingSchema.safeParse(finding).success).toBe(true);
    expect(
      ReviewAgentOutputSchema.safeParse({
        verdict: "request_changes",
        findings: [finding],
        summary: "A blocking issue remains.",
      }).success,
    ).toBe(true);
    expect(ReviewFindingSchema.safeParse({ ...finding, line: 0 }).success).toBe(
      false,
    );

    const event = {
      eventId: "evt_1",
      type: "runner.completed",
      actor: "orchestrator",
      createdAt: "2026-12-28T00:00:00.000Z",
      runId: "run_1",
      batchId: "batch_1",
      reason: "Red check completed",
      artifactRefs: ["evidence:red_1"],
    };
    expect(ActivityEventSchema.safeParse(event).success).toBe(true);
    expect(
      ActivityEventSchema.safeParse({ ...event, type: "unknown.event" })
        .success,
    ).toBe(false);
  });

  it("requires generated tests and valid red evidence in code-agent inputs", () => {
    const codeInput = {
      requirement: {
        text: "Reject blank task titles",
        repoProfileId: "task-manager",
        baseRef: "main",
        constraints: [],
      },
      batch,
      repoSnapshot: { baseCommit: "abc123", files: [] },
      testPatches: [patch],
      redEvidence,
    };

    expect(CodeAgentInputSchema.safeParse(codeInput).success).toBe(true);
    expect(
      CodeAgentInputSchema.safeParse({ ...codeInput, testPatches: [] }).success,
    ).toBe(false);
    expect(
      CodeAgentInputSchema.safeParse({
        ...codeInput,
        redEvidence: { ...redEvidence, classification: "harness_error" },
      }).success,
    ).toBe(false);
  });
});

describe("batch transitions and TDD gate", () => {
  it("allows only declared lifecycle transitions", () => {
    expect(canTransitionBatch("PLANNED", "TEST_GENERATING")).toBe(true);
    expect(canTransitionBatch("RED_CONFIRMED", "CODE_GENERATING")).toBe(true);
    expect(canTransitionBatch("PLANNED", "CODE_GENERATING")).toBe(false);
    expect(canTransitionBatch("INTEGRATED", "PLANNED")).toBe(false);
  });

  it("requires generated tests and a valid assertion red before confirming or starting code", () => {
    const gateInput = { testPatches: [patch], redEvidence };

    expect(canStartCodeGeneration(gateInput)).toBe(true);
    expect(() =>
      assertBatchTransition("RED_CHECK_RUNNING", "RED_CONFIRMED", gateInput),
    ).not.toThrow();
    expect(() =>
      assertBatchTransition("RED_CONFIRMED", "CODE_GENERATING", gateInput),
    ).not.toThrow();
    expect(canStartCodeGeneration({ testPatches: [], redEvidence })).toBe(false);
    expect(() =>
      assertBatchTransition("RED_CHECK_RUNNING", "RED_CONFIRMED"),
    ).toThrow(/Code generation is blocked/);
    expect(() =>
      assertBatchTransition("RED_CONFIRMED", "CODE_GENERATING", {
        testPatches: [patch],
        redEvidence: { ...redEvidence, classification: "harness_error" },
      }),
    ).toThrow(/Code generation is blocked/);
    expect(() =>
      assertBatchTransition("RED_CONFIRMED", "CODE_GENERATING"),
    ).toThrow(/Code generation is blocked/);
  });

  it.each([
    ["harness error", { classification: "harness_error" }],
    ["timeout", { classification: "timeout" }],
    ["runner error", { classification: "runner_error" }],
    ["unexpected pass", { classification: "pass", exitCode: 0, failed: 0 }],
  ] as const)(
    "does not accept %s as valid red evidence",
    (_name, overrides) => {
      const evidence = { ...redEvidence, ...overrides };
      expect(ValidRedEvidenceSchema.safeParse(evidence).success).toBe(false);
      expect(
        CodeGenerationGateSchema.safeParse({
          testPatches: [patch],
          redEvidence: evidence,
        }).success,
      ).toBe(false);
    },
  );

  it("rejects code generation unless the prior state is RED_CONFIRMED", () => {
    expect(() =>
      assertBatchTransition("TESTS_READY", "CODE_GENERATING", {
        testPatches: [patch],
        redEvidence,
      }),
    ).toThrow("Invalid batch transition: TESTS_READY -> CODE_GENERATING");
  });
});
