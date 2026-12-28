# 04 — Repository Structure

## Recommended monorepo

```text
patchpilot/
├── apps/
│   ├── web/                         # React + Vite UI
│   │   ├── src/components/
│   │   ├── src/pages/
│   │   ├── src/api/
│   │   └── src/state/
│   └── orchestrator/                # Node API and scheduler
│       ├── src/http/routes/
│       ├── src/workflows/
│       ├── src/scheduler/
│       ├── src/persistence/
│       └── src/main.ts
├── packages/
│   ├── contracts/                   # shared schemas and TypeScript types
│   ├── agents/
│   │   ├── test-agent/
│   │   ├── code-agent/
│   │   ├── review-agent/
│   │   └── adapters/                # deterministic adapter; optional model adapter later
│   ├── runner/                      # fixed command profiles, timeouts, output limits
│   ├── workspace/                   # snapshots, patch validation, worktrees
│   ├── trust/                       # identity validation and reputation ledger
│   └── ui-kit/                      # optional shared UI pieces
├── examples/
│   └── task-manager-ts/             # safe sample repository/template
│       ├── src/
│       ├── tests/
│       └── package.json
├── docs/
│   ├── architecture.md
│   ├── threat-model.md
│   ├── agent-prompts.md
│   └── demo-script.md
├── scripts/
│   ├── dev-local.mjs
│   └── reset-demo.mjs
├── .env.example                     # names only; no real secrets
├── package.json
├── pnpm-workspace.yaml
├── tsconfig.base.json
└── README.md
```

## Ownership boundaries

- `contracts`: Zod schemas and inferred TypeScript types; no business logic.
- `agents/*`: pure functions/adapters that accept contract inputs and return contract outputs. They do not write to shared state.
- `orchestrator/workflows`: authoritative state transitions and stage sequencing.
- `runner`: executes only a known profile ID, never a free-form command supplied by an agent.
- `workspace`: validates patch paths and manages isolated batch worktrees.
- `trust`: verifies agent identity and appends reputation events; no agent can self-award.
- `web`: presentation and user decisions; no command execution or secrets.

## Tooling choice

Use pnpm workspaces, TypeScript, Zod for runtime validation, React + Vite, Node.js, SQLite (e.g. better-sqlite3) for local runs, and Vitest for the example project. Keep package count small if workspace setup slows the hackathon: use one app with folders first, then split packages without changing contracts.

## Naming conventions

- IDs: UUID or prefixed strings (`run_`, `batch_`, `evt_`).
- Files: kebab-case; React components PascalCase.
- Agent functions: `runTestAgent`, `runCodeAgent`, `runReviewAgent`.
- Stage output artifacts: immutable versioned records, never silently overwritten.

## Environment variables

Only the optional model adapter should need provider credentials. Keep them server-side in the orchestrator environment. The deterministic adapter and the core demo must run with no `.env` file. Never use `VITE_` for secrets because those values become client-visible.
