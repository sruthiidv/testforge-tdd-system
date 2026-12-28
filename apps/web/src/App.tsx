const sections = [
  {
    title: "Agents",
    description: "Agent status and assigned work will appear here.",
  },
  {
    title: "Batches",
    description: "Planned implementation batches will appear here.",
  },
  {
    title: "Activity",
    description: "Run events and decisions will appear here.",
  },
];

function App() {
  return (
    <main className="dashboard">
      <header className="page-header">
        <div className="brand-mark" aria-hidden="true">
          T
        </div>
        <div>
          <p className="eyebrow">Human-supervised development</p>
          <h1>TestForge</h1>
          <p className="intro">
            A clear view of your test-first development workflow.
          </p>
        </div>
      </header>

      <div className="section-grid">
        {sections.map(({ title, description }) => (
          <section
            className="panel"
            aria-labelledby={`${title.toLowerCase()}-heading`}
            key={title}
          >
            <div className="panel-heading">
              <h2 id={`${title.toLowerCase()}-heading`}>{title}</h2>
              <span className="empty-indicator" aria-label="Empty">
                0
              </span>
            </div>
            <p className="empty-state">{description}</p>
          </section>
        ))}
      </div>
    </main>
  );
}

export default App;
