import SectionPanel from "../components/SectionPanel";
import StatusBadge from "../components/StatusBadge";
import {
  activityPreview,
  agentPreviews,
  batchStateLabels,
  diffPreview,
  greenEvidence,
  previewBatchStates,
  previewPlan,
  previewRequirement,
  redEvidence,
  reviewFindings,
  tddStages,
} from "../state/dashboard-fixtures";

function DashboardPage() {
  return (
    <main className="dashboard">
      <header className="page-header">
        <div className="brand-mark" aria-hidden="true">
          T
        </div>
        <div className="page-title">
          <p className="eyebrow">Human-supervised development</p>
          <h1>TestForge</h1>
          <p className="intro">
            A test-first workflow with visible evidence and human-controlled
            integration.
          </p>
        </div>
        <StatusBadge state="preview" label="Static preview only" />
      </header>

      <p className="preview-notice" role="note">
        Preview data only — not connected to a live Orchestrator. No changes are
        run or integrated from this dashboard.
      </p>

      <div className="dashboard-grid">
        <SectionPanel
          title="Requirement"
          description="A preview of the requirement intake."
          className="requirement-panel"
        >
          <form className="requirement-form">
            <label htmlFor="requirement">Requirement</label>
            <textarea id="requirement" defaultValue={previewRequirement} />
            <label htmlFor="sample-repository">Sample repository</label>
            <select id="sample-repository" defaultValue="task-manager-ts">
              <option value="task-manager-ts">task-manager-ts</option>
            </select>
            <button className="button button-primary" type="button" disabled>
              Generate plan
            </button>
            <p className="muted-note">Available when the Orchestrator is connected.</p>
          </form>
        </SectionPanel>

        <SectionPanel
          title="Proposed plan"
          description={previewPlan.summary}
          className="plan-panel"
        >
          <ol className="plan-list">
            {previewPlan.batches.map((batch, index) => (
              <li className="plan-item" key={batch.batchId}>
                <span className="plan-number">{index + 1}</span>
                <div>
                  <h3>{batch.title}</h3>
                  <p>{batch.goal}</p>
                  <p className="path-list">
                    Tests: {batch.allowedTestPaths.join(", ")}
                    <br />
                    Production: {batch.allowedProductionPaths.join(", ")}
                  </p>
                  {batch.dependsOn.length > 0 && (
                    <p className="dependency">
                      Depends on {batch.dependsOn.join(", ")}
                    </p>
                  )}
                </div>
              </li>
            ))}
          </ol>
        </SectionPanel>

        <SectionPanel
          title="Agents"
          description="Local deterministic roles and their boundaries."
          className="agents-panel"
        >
          <div className="agent-list">
            {agentPreviews.map((agent) => (
              <article className="agent-card" key={agent.id}>
                <div className="card-title-row">
                  <h3>{agent.name}</h3>
                  <StatusBadge state={agent.status} label="Not running" />
                </div>
                <p>{agent.responsibility}</p>
                <p className="capability">{agent.capability}</p>
              </article>
            ))}
          </div>
        </SectionPanel>

        <SectionPanel
          title="Batches"
          description="Preview states; these are not active jobs."
          className="batches-panel"
        >
          <ol className="batch-list">
            {previewPlan.batches.map((batch) => {
              const state =
                previewBatchStates.find((item) => item.batchId === batch.batchId)
                  ?.state ?? "PLANNED";

              return (
                <li className="batch-card" key={batch.batchId}>
                  <div className="card-title-row">
                    <h3>{batch.title}</h3>
                    <StatusBadge state={state} label={batchStateLabels[state]} />
                  </div>
                  <p>{batch.goal}</p>
                  <p className="dependency">
                    {batch.dependsOn.length > 0
                      ? `Depends on ${batch.dependsOn.join(", ")}`
                      : "No dependencies"}
                  </p>
                </li>
              );
            })}
          </ol>
          <h3 className="subsection-title">Required order within each batch</h3>
          <ol className="tdd-sequence">
            {tddStages.map((stage, index) => (
              <li
                className={stage.complete ? "stage-complete" : "stage-pending"}
                key={stage.label}
              >
                <span className="stage-number">{index + 1}</span>
                <span>{stage.label}</span>
                <span className="stage-state">
                  {stage.complete ? "Done in preview" : "Required"}
                </span>
              </li>
            ))}
          </ol>
        </SectionPanel>

        <SectionPanel
          title="Test evidence"
          description="Illustrative evidence only."
          className="evidence-panel"
        >
          <div className="evidence-list">
            {[redEvidence, greenEvidence].map((evidence) => (
              <article className="evidence-card" key={evidence.kind}>
                <div className="card-title-row">
                  <h3>{evidence.kind === "red" ? "Red check" : "Green check"}</h3>
                  <StatusBadge
                    state={evidence.classification}
                    label={evidence.classification}
                  />
                </div>
                <p>
                  Profile <code>{evidence.commandProfileId}</code> · exit code{" "}
                  {evidence.exitCode} · {evidence.durationMs} ms
                </p>
                <p>
                  {evidence.passed} passed · {evidence.failed} failed ·{" "}
                  {evidence.skipped} skipped
                </p>
                <pre>{evidence.stdoutExcerpt}</pre>
              </article>
            ))}
          </div>
        </SectionPanel>

        <SectionPanel
          title="Diff preview"
          description="Example patch display; not an applied change."
          className="diff-panel"
        >
          <pre className="diff-output">
            <code>{diffPreview}</code>
          </pre>
        </SectionPanel>

        <SectionPanel
          title="Review"
          description="Advisory findings do not approve integration."
          className="review-panel"
        >
          <ul className="finding-list">
            {reviewFindings.map((finding) => (
              <li className="finding-card" key={finding.findingId}>
                <div className="card-title-row">
                  <h3>{finding.title}</h3>
                  <StatusBadge
                    state={finding.severity}
                    label={`${finding.severity}${finding.blocking ? " · blocking" : ""}`}
                  />
                </div>
                <p>{finding.detail}</p>
                <p className="finding-category">{finding.category}</p>
              </li>
            ))}
          </ul>
        </SectionPanel>

        <SectionPanel
          title="Activity"
          description="Chronological preview events."
          className="activity-panel"
        >
          <ol className="activity-list">
            {activityPreview.map((event) => (
              <li className="activity-item" key={event.eventId}>
                <StatusBadge state={event.type} label={event.type} />
                <div>
                  <p>{event.reason}</p>
                  <time dateTime={event.createdAt}>
                    {new Date(event.createdAt).toLocaleString()}
                  </time>
                </div>
              </li>
            ))}
          </ol>
        </SectionPanel>

        <SectionPanel
          title="Run controls"
          description="Controls are unavailable in this static preview."
          className="controls-panel"
        >
          <div className="control-list">
            {["Pause", "Stop", "Retry", "Approve", "Reject"].map((action) => (
              <button
                className="button"
                disabled
                key={action}
                type="button"
              >
                {action}
              </button>
            ))}
          </div>
          <p className="muted-note">Controls are not connected to a live Orchestrator.</p>
        </SectionPanel>
      </div>
    </main>
  );
}

export default DashboardPage;
