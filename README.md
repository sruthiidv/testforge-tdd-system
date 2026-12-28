# TestForge

TestForge is a human-supervised, test-driven development system. This repository
contains the initial UI and local orchestrator foundation; agent behavior and
workflow execution are not implemented yet.

## Requirements

- Node.js 20 or newer
- npm (included with Node.js)

## Setup

This repository uses pnpm workspaces. With Node.js installed, enable pnpm
through Corepack and install dependencies from the repository root:

```bash
corepack enable
pnpm install
```

## Run locally

Start the Vite UI and local orchestrator together:

```bash
pnpm dev
```

Open <http://127.0.0.1:5173> for the dashboard. The orchestrator listens on
<http://127.0.0.1:3001>; its health check is available at
<http://127.0.0.1:3001/api/health>.

Useful individual and verification commands:

```bash
pnpm dev:web
pnpm dev:orchestrator
pnpm build
pnpm test
```

## Repository layout

- `apps/web/` — React + Vite dashboard
- `apps/orchestrator/` — local Node.js HTTP service
- `packages/contracts/` — reserved for shared request and response contracts
- `packages/agents/` — reserved for agent modules; no agent behavior yet
- `packages/runner/` — reserved for fixed, allowlisted test execution
- `packages/workspace/` — reserved for snapshots, patch validation, and worktrees
- `packages/trust/` — reserved for agent identity and reputation
- `examples/task-manager-ts/` — reserved for the disposable demo project
- `agent-tdd-sdd/` — project requirements and design specifications

The orchestrator binds to localhost and currently exposes only a health check.
It does not execute commands or agent-provided code.

## Python TDD system

The repository also includes a Python implementation of a probabilistic TDD multi-agent system. See [its documentation](docs/python-tdd-system.md) for architecture, setup, and usage.

