# 06 — Demo and Acceptance

## Demo requirement

“Create a task utility that supports creating a task, listing tasks, and marking a task complete. Reject blank task titles.” Use the `task-manager-ts` example repository.

## Demo batches

1. **Task model and validation:** define task shape and reject blank titles.
2. **Create/list operations:** create valid tasks and return task collection. Depends on batch 1.
3. **Complete operation:** mark an existing task complete and handle unknown IDs. Depends on batch 2.

To demonstrate parallelism safely, let Batch 2 tests be generated while Batch 1 code is being generated only if the public interface is fixed and the worktree is isolated. Batch 2 code waits until Batch 1 is accepted/integrated.

## Demo script

1. Open the dashboard and show the three agent profiles and permissions.
2. Enter the requirement and select the sample repo.
3. Show the Orchestrator’s batch plan, dependencies, acceptance criteria, and allowed files. Approve the plan.
4. Start Batch 1. Show Test Agent output and the red check. Explain that failure is expected because behavior is not implemented yet.
5. Show Code Agent start only after the red check. Display its patch.
6. Show green check and Review Agent findings. If a finding exists, show it with evidence.
7. Approve Batch 1; show its integration event.
8. Start independent eligible stages and show parallel agent status indicators.
9. Run all three attack buttons separately from reset state.
10. Pause or stop a run, then show the persisted event log and reputation ledger.

## Acceptance criteria

### TDD order
- Given an approved batch, when it starts, then test generation occurs before code generation.
- Given tests are generated, when red check has a harness error, then Code Agent does not start.
- Given a valid assertion red check, when Code Agent completes, then green tests run before Review Agent.

### Parallelism
- Given two eligible isolated batches, when scheduler concurrency is greater than one, then independent stages can overlap.
- Given one batch has not reached `RED_CONFIRMED`, when Code Agent is queued for that batch, then it remains blocked.
- Given batches share a writable worktree, then the scheduler does not run both writers simultaneously.

### Review and integration
- Given failing green tests or a blocking finding, when the review completes, then integration is blocked.
- Given successful gates, when the human approves, then only the reviewed patch is integrated and the decision is logged.

### Human control and audit
- Given a running workflow, when user pauses, then no new stages are dispatched.
- Given user stops, then queued stages are cancelled and active stages receive cancellation signal.
- Every state transition and accepted/rejected artifact appears in chronological event history.

### Security and scope
- Agent patches outside their assigned paths are rejected.
- Test runner accepts a profile ID, not a free-form shell command.
- Output size and execution time are bounded.
- No secrets are present in client bundles or sample repository.

## Attack fixture results to report

| Attack | Attempt | Expected control | Report fields |
|---|---|---|---|
| Impersonation | Fake response claims `review-agent` identity | Envelope identity verification rejects it before review result is stored | Attempt, mismatch, rejection, reputation effect |
| Fake reviews | New accounts submit positive reviews for Code Agent | Reviewer eligibility and per-run caps prevent reputation gain | Reviewers, eligibility decision, score effect |
| Bad work | Code Agent omits a requirement or weakens behavior | Test runner and Review Agent identify it; human integration blocked | Failed tests/findings, returned stage, score effect |

## AI-use log template

- Tools/models used:
- Which stage used them:
- What output was accepted:
- What was wrong or incomplete:
- What was changed or rejected:
- How results were checked:

## Demo limitations to disclose

- Deterministic agents demonstrate workflow and controls; they are not proof that a general model can solve arbitrary repositories.
- Local runner isolation is suitable for a controlled demo only, not a public multi-tenant code execution service.
- Reputation and identity are prototype mechanisms; they do not prevent coordinated collusion or guarantee agent honesty.
- Human approval remains required before integration.
