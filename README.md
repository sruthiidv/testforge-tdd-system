# PatchPilot: SDD Package

## Purpose

PatchPilot is a human-supervised, test-driven development (TDD) system that takes a software requirement, plans small implementation batches, generates tests before production code, generates code against those tests, and reviews the resulting changes. Its three agent services are Test Agent, Code Agent, and Review Agent. An Orchestrator coordinates them and owns workflow state.

## Core execution rule

Within a batch, TDD ordering is strict: tests are generated and run before implementation; then implementation is generated and tests are rerun; then review occurs. Parallelism is across independent batches: while Code Agent implements batch N, Test Agent may prepare tests for batch N+1, and Review Agent may review a completed batch. Each active batch uses an isolated worktree or a non-overlapping file set.

## Package map

- `01-architecture.md` — system context, components, flows, trust boundaries, deployment shape.
- `02-requirements-and-scope.md` — product requirements, non-goals, user journeys, constraints.
- `03-contracts-and-state.md` — schemas, service contracts, batch lifecycle, failure handling.
- `04-repository-structure.md` — recommended monorepo layout and module ownership.
- `05-build-plan.md` — staged implementation plan and milestones.
- `06-demo-and-acceptance.md` — demo script, acceptance criteria, attack simulations, AI-use log template.

## MVP decisions

- Use TypeScript, React + Vite for the UI, and a local Node.js orchestrator for the first usable version.
- Keep agents as separate modules with strict input/output contracts; do not require three separately deployed microservices for the demo.
- Run only a fixed, allowlisted test command against a disposable sample repository.
- Use a mock/deterministic agent adapter by default so the MVP works without paid model access. A model adapter can be added later.
- Persist demo runs locally (SQLite or JSONL). Do not put secrets in the repository or browser bundle.
- Require human approval before integrating a reviewed batch.

## Suggested first task

Build a small TypeScript task utility from a requirement, such as creating tasks, listing tasks, and rejecting blank titles. This gives clear tests, small batches, and visible red/green TDD results.
