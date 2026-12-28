import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("TestForge dashboard", () => {
  it("shows the project name and empty workflow sections", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { level: 1, name: "TestForge" }),
    ).toBeTruthy();
    expect(screen.getByRole("region", { name: "Agents" })).toBeTruthy();
    expect(screen.getByRole("region", { name: "Batches" })).toBeTruthy();
    expect(screen.getByRole("region", { name: "Activity" })).toBeTruthy();
  });
});
