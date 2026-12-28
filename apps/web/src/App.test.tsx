import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import App from "./App";

afterEach(() => {
  cleanup();
});

describe("TestForge dashboard", () => {
  it("shows the project name and labels fixture content as a preview", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { level: 1, name: "TestForge" }),
    ).toBeTruthy();
    expect(screen.getByText(/static preview only/i)).toBeTruthy();
    expect(screen.getByRole("note").textContent).toContain(
      "not connected to a live Orchestrator",
    );
  });

  it("renders requirement intake and the proposed three-batch plan", () => {
    render(<App />);

    expect(screen.getByRole("textbox", { name: "Requirement" })).toBeTruthy();
    expect(
      screen.getByRole("combobox", { name: "Sample repository" }),
    ).toBeTruthy();
    expect(
      screen.getByRole("button", { name: "Generate plan" }).hasAttribute(
        "disabled",
      ),
    ).toBe(true);

    const plan = screen.getByRole("region", { name: "Proposed plan" });
    expect(plan.textContent).toContain("Task model and validation");
    expect(plan.textContent).toContain("Create and list tasks");
    expect(plan.textContent).toContain("Complete a task");
  });

  it("shows agent roles and their limited capabilities", () => {
    render(<App />);

    const agents = screen.getByRole("region", { name: "Agents" });
    expect(agents.textContent).toContain("Test Agent");
    expect(agents.textContent).toContain("Code Agent");
    expect(agents.textContent).toContain("Review Agent");
    expect(agents.textContent).toContain("assigned test paths only");
    expect(agents.textContent).toContain("assigned production paths only");
    expect(agents.textContent).toContain("review findings only");
  });

  it("shows batch states and the per-batch TDD sequence", () => {
    render(<App />);

    const batches = screen.getByRole("region", { name: "Batches" });
    expect(batches.textContent).toContain("Awaiting human approval");
    expect(batches.textContent).toContain("Planned");
    expect(batches.textContent).toContain("Blocked by dependency");
    expect(batches.textContent).toContain("Tests generated");
    expect(batches.textContent).toContain("Valid red check");
    expect(batches.textContent).toContain("Code generated");
    expect(batches.textContent).toContain("Green check");
    expect(batches.textContent).toContain("Review");
    expect(batches.textContent).toContain("Human approval");
  });

  it("shows test evidence, a diff preview, review findings, and activity", () => {
    render(<App />);

    expect(screen.getByRole("region", { name: "Test evidence" })).toBeTruthy();
    expect(screen.getByText("assertion_failure")).toBeTruthy();
    expect(screen.getByText("pass")).toBeTruthy();
    expect(screen.getByRole("region", { name: "Diff preview" })).toBeTruthy();
    expect(screen.getByText(/src\/task-manager\.ts/)).toBeTruthy();
    expect(screen.getByRole("region", { name: "Review" })).toBeTruthy();
    expect(screen.getByText("Integration requires human approval")).toBeTruthy();
    expect(screen.getByRole("region", { name: "Activity" })).toBeTruthy();
    expect(screen.getByText("plan.approved")).toBeTruthy();
  });

  it("renders human controls as unavailable until an orchestrator is connected", () => {
    render(<App />);

    const controls = screen.getByRole("region", { name: "Run controls" });
    for (const name of ["Pause", "Stop", "Retry", "Approve", "Reject"]) {
      expect(screen.getByRole("button", { name }).hasAttribute("disabled")).toBe(
        true,
      );
    }
    expect(controls.textContent).toContain("not connected");
  });
});
