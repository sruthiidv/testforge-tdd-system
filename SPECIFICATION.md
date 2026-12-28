# Probabilistic TDD Multi-Agent System Specification
**Spec Version:** 1.0.0  
**Methodology:** Spec-Driven Development (SDD) & Test-Driven Development (TDD)  
**Target Environment:** Python 3.10+ (macOS / Linux / Windows)  

---

## 1. Executive Summary & Vision

The **Probabilistic TDD Multi-Agent System** is an asynchronous, high-throughput software development pipeline designed to automate end-to-end software engineering using Test-Driven Development principles.

The system is composed of:
1. **Orchestrator Agent**: Deconstructs user requirements into architectural plans, dependency DAGs, file hierarchies, and batched execution streams.
2. **Test Generation Agent ($A_{\text{test}}$)**: Generates comprehensive test suites (unit, edge case, property-based, regression) according to TDD principles before code is written.
3. **Code Generation Agent ($A_{\text{code}}$)**: Picks up generated test cases as they stream in parallel and synthesizes minimal, optimal implementation code that satisfies the tests.
4. **Review Agent ($A_{\text{review}}$)**: Performs static analysis, executes test suites in an isolated sandbox, computes probabilistic quality scores, and drives automated feedback loops.

### Key Constraints & Design Principles
- **Parallel Pipelining across Batches**: Generation and review occur in overlapping asynchronous batches ($Test \to Code \to Review$) using bounded async queues, maximizing concurrency.
- **Zero-Cost / Free-Tier Accessibility**: Works natively with local LLMs (Ollama), free-tier cloud APIs (Groq, Google Gemini, Hugging Face, OpenRouter free models), and includes a built-in probabilistic offline simulation engine that requires $0 and zero API keys to run.
- **Probabilistic Foundations**: Code and test generation are treated as stochastic sampling over token/hypothesis spaces. Multi-candidate stochastic generation ($N$ samples), Monte Carlo pass-rate estimation, temperature scheduling, and Bayesian review scoring govern acceptance and refinement.

```mermaid
flowchart TD
    User([User Requirement]) --> Orchestrator[Orchestrator Agent]
    Orchestrator -->|Decompose & Batch Plan| BatchQueue[(Async Batch Queue)]
    
    subgraph Parallel Streaming Pipeline
        BatchQueue -->|Batch i| TestAgent[Test Agent\n(Probabilistic TDD Gen)]
        TestAgent -->|Stream Test Specs| TestQueue[(Test Queue)]
        TestQueue -->|Batch i| CodeAgent[Code Agent\n(Stochastic Code Synthesis)]
        CodeAgent -->|Stream Impl + Tests| ReviewQueue[(Review Queue)]
        ReviewQueue -->|Batch i| ReviewAgent[Review Agent\n(Sandbox Exec + Bayesian Review)]
        
        ReviewAgent -->|Refinement Feedback| CodeAgent
    end
    
    ReviewAgent -->|Approved Artifacts| RepoBuilder[Repository Builder]
    RepoBuilder --> OutputRepo[(Generated Project Repo)]
```

---

## 2. Agent Architecture & Role Specifications

### 2.1. Orchestrator Agent
- **Inputs**: User prompt / requirement string, optional configuration (language, framework, free provider choice, probabilistic parameters).
- **Responsibilities**:
  1. Semantic requirement analysis and domain boundary mapping.
  2. Generation of a modular Project Blueprint: Directory tree, module interfaces, and dependency Directed Acyclic Graph (DAG).
  3. Topological sorting of dependencies into sequential or concurrent **Module Batches**.
  4. Dispatching batches into the streaming asynchronous pipeline.
  5. Aggregation of final approved code modules and orchestration of repo generation on disk.

### 2.2. Test Generation Agent ($A_{\text{test}}$)
- **Inputs**: Module specifications, interface definitions, requirements, and dependent module context.
- **TDD Contract**:
  - Tests must define clear inputs, expected outputs, type signatures, and assertions.
  - Tests must test both happy paths and boundary/error conditions.
  - Tests are synthesized using **stochastic candidate generation** with temperature $T_{\text{test}} \in [0.4, 0.8]$ to explore diverse failure modes and edge cases.
- **Outputs**: `TestModule` containing executable test files (e.g. `pytest` suites), test metadata, and required test fixtures.

### 2.3. Code Generation Agent ($A_{\text{code}}$)
- **Inputs**: `TestModule` (the failing test specifications), interface contract, and previous review feedback (if iterating).
- **Synthesis Contract**:
  - Implements the exact module code to pass all given test cases without test pollution or hardcoded mocks.
  - Generates $K$ probabilistic candidates using nucleus sampling ($\text{top\_p} = 0.95, T_{\text{code}} \in [0.2, 0.7]$).
  - Selects the optimal candidate based on syntactic validation and heuristic confidence.
- **Outputs**: `CodeModule` containing source implementation files, docstrings, type annotations, and module exports.

### 2.4. Review & Validation Agent ($A_{\text{review}}$)
- **Inputs**: Paired `CodeModule` and `TestModule`.
- **Review Protocol**:
  1. **Sandbox Execution**: Runs the test suite in an isolated Python environment using `pytest` runner.
  2. **Static Quality Evaluation**: Checks AST validity, docstrings, type hints, and code complexity.
  3. **Probabilistic Scoring**: Computes a Bayesian confidence score $S \in [0.0, 1.0]$:
     $$S = w_1 \cdot \text{PassRate} + w_2 \cdot \text{CoverageScore} + w_3 \cdot \text{StaticQuality} + w_4 \cdot \text{HeuristicConfidence}$$
  4. **Decision Boundary**:
     - If $S \ge \theta_{\text{accept}}$ (e.g., $0.85$) and $\text{PassRate} == 1.0$: **Approve Module**.
     - If $S < \theta_{\text{accept}}$ and retry count $< M_{\text{max\_retries}}$: **Emit Feedback Diagnostics** to Code Agent.
     - If max retries reached: Mark with warning flag and best-effort candidate.

---

## 3. Parallel Batch Pipeline Architecture

### 3.1. Producer-Consumer Queue Model
To achieve parallel pipeline streaming without blocking subsequent batches:
- **Queue 1 (`Q_plan`)**: Orchestrator pushes `ModuleBatch` instances.
- **Queue 2 (`Q_test_to_code`)**: Test Agent consumes `ModuleBatch`, generates tests, and pushes `TestArtifact` instances.
- **Queue 3 (`Q_code_to_review`)**: Code Agent consumes `TestArtifact`, generates code, and pushes `CandidateArtifact` instances.
- **Queue 4 (`Q_review_to_out`)**: Review Agent validates and either marks done or pushes back feedback into Code Agent's priority queue.

```
Time step t1: TestAgent generates Batch 1
Time step t2: TestAgent generates Batch 2 || CodeAgent generates Batch 1
Time step t3: TestAgent generates Batch 3 || CodeAgent generates Batch 2 || ReviewAgent tests Batch 1
```

### 3.2. Asynchronous Concurrency
Implemented using Python `asyncio` tasks and queues:
- `asyncio.Queue(maxsize=batch_capacity)` to maintain backpressure.
- `asyncio.gather()` / `asyncio.create_task()` for non-blocking worker pools.
- Cancellation and graceful shutdown handlers on error or completion.

---

## 4. Probabilistic Engineering & Mathematical Framework

### 4.1. Probabilistic Sampling Formulation
Let an LLM generate tokens $x_t \sim P(x_t \mid x_{<t}, \text{Prompt})$:
- **Temperature Scaling ($T$)**:
  $$P_T(x_i) = \frac{\exp(z_i / T)}{\sum_j \exp(z_j / T)}$$
- **Top-p (Nucleus) Sampling**: Tokens sampled from minimal set $V^{(p)}$ such that $\sum_{x \in V^{(p)}} P(x) \ge p$.
- **Stochastic Mutation for Edge Cases**: The Test Agent varies $T$ across test cases to uncover subtle invariants.

### 4.2. Bayesian Pass-Rate & Confidence Estimation
Given $k$ test cases passing out of $n$ total tests, we model the true reliability $\theta$ with a Beta prior:
$$\theta \sim \text{Beta}(\alpha_0 + k, \beta_0 + (n - k))$$
where $\alpha_0 = 2, \beta_0 = 1$. The expected reliability is:
$$\mathbb{E}[\theta] = \frac{\alpha_0 + k}{\alpha_0 + \beta_0 + n}$$

### 4.3. Offline Probabilistic Simulation Engine
For students with zero budget and no API keys:
- A deterministic yet stochastic grammar-based code & test synthesis engine (`ProbabilisticEngine`).
- Capable of generating valid Python code, mathematical functions, algorithms, data structures, and Pytest suites offline using probabilistic syntax trees and template distributions.

---

## 5. Free-Tier & Local LLM Provider Matrix

| Provider | Model Family | Cost | Protocol / Client | Auth / Key Req |
| :--- | :--- | :--- | :--- | :--- |
| **Offline Simulator** | Probabilistic Rule/AST Model | **$0.00** | Native Python | None (100% Offline) |
| **Ollama (Local)** | Llama 3, Qwen 2.5, DeepSeek R1, Mistral | **$0.00** | HTTP / REST (`http://localhost:11434`) | None (Local hardware) |
| **Groq Free Tier** | Llama 3.3 70B, Llama 3.1 8B, Gemma 2 | **$0.00** | OpenAI-compatible endpoint | Free API Key |
| **Google Gemini Free**| Gemini 1.5 Flash / Flash-8B | **$0.00** | Google Generative AI API | Free Google AI Key |
| **OpenRouter Free** | DeepSeek, Llama Free tiers | **$0.00** | OpenAI-compatible endpoint | Free OpenRouter Key |
| **Hugging Face** | Free Serverless Inference API | **$0.00** | HF Inference API | Free HF Token |

---

## 6. Data Schemas & Models (Pydantic / Dataclasses)

### 6.1. Core Types
- `RequirementSpec`: User goal, language, constraints, probabilistic parameters.
- `ModuleSpec`: File path, class/function signatures, dependencies, description.
- `ProjectPlan`: List of `ModuleSpec` in topological batch order, project directory layout.
- `TestCaseSpec` & `TestModule`: Source code of test file, fixtures, target module path.
- `CodeModule`: Source code of implementation, file path, exports, dependencies.
- `ExecutionResult`: Sandbox run output, pass/fail booleans, stdout, stderr, execution duration.
- `ReviewReport`: Numerical score $S$, pass rate, diagnostic messages, approval status, retry count.
- `PipelineTelemetry`: Latencies, token counts, batch throughput, pass rate progression.

---

## 7. Sandbox Execution & Safety Guarantees

1. **Isolation**: Tests execute in ephemeral sub-processes or temporary directories with strict timeouts ($\le 15s$) to prevent infinite loops.
2. **Environment Sanitization**: Disallows unsafe destructive shell commands; limits module imports to project files and standard library + pytest.
3. **Deterministic Output Capture**: Captures exact traceback and failing assertions for automated feedback into the Code Generation Agent.

---

## 8. CLI & User Experience

- **Interactive CLI**: Rich terminal UI with live progress bars, ASCII stream pipes, colored logs per agent:
  - 🔵 **Orchestrator** (Blue)
  - 🟡 **Test Agent** (Yellow)
  - 🟢 **Code Agent** (Green)
  - 🟣 **Review Agent** (Magenta)
  - 🌟 **Repo Builder** (Cyan)
- **CLI Options**:
  ```bash
  python -m tdd_system.cli "Build an async task queue with priority scheduling and retry logic" \
    --provider offline \
    --batch-size 2 \
    --temperature 0.6 \
    --output-dir ./generated_project
  ```
- **Live Stream Dashboard**: Real-time batch progression visualizer showing queue depths and agent state.

---

## 9. Verification & Acceptance Criteria

1. **Unit Test Coverage**: >90% coverage across all system modules (`tests/`).
2. **Offline Mode Functionality**: System completes end-to-end requirement-to-code execution in 100% offline mode with zero network access.
3. **Pipelined Concurrency**: Batches are processed asynchronously and streaming across queues with measurable time overlap.
4. **TDD Contract Enforcement**: Generated tests run first, fail before implementation, and pass after implementation in sandbox.
5. **Robust Error Recovery**: Code review feedback cycle corrects synthetic bugs and converges to passing state.
