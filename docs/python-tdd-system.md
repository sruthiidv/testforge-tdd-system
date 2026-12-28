# Probabilistic TDD Multi-Agent System 🚀

An asynchronous, batch-pipelined multi-agent system designed for **Test-Driven Development (TDD)** using **free / zero-cost resources** with **probabilistic code and test synthesis**.

---

## Architecture & Agent Roles

The system uses 3 specialized development agents coordinated by an intelligent orchestrator:

```
                          [ User Requirement ]
                                    │
                                    ▼
                        [ Orchestrator Agent ]
                 (Decomposes into Batches & Plan DAG)
                                    │
     ┌──────────────────────────────┴──────────────────────────────┐
     │                                                             │
     ▼                                                             ▼
[ Batch 1 ]                                                   [ Batch 2 ]
     │                                                             │
     ▼                                                             ▼
[ Test Generation Agent ]                                     [ Test Generation Agent ]
(TDD Tests with Edge Cases)                                   (TDD Tests with Edge Cases)
     │                                                             │
     ▼                                                             ▼
[ Code Generation Agent ]                                     [ Code Generation Agent ]
(Multi-Candidate Synthesis)                                   (Multi-Candidate Synthesis)
     │                                                             │
     ▼                                                             ▼
[ Review & Validation Agent ]                                 [ Review & Validation Agent ]
(Sandbox Pytest + Bayesian Score)                             (Sandbox Pytest + Bayesian Score)
     │                                                             │
     └──────────────────────────────┬──────────────────────────────┘
                                    │
                                    ▼
                          [ Repository Builder ]
                       (Production Code & Tests)
```

1. **Orchestrator Agent**: Deconstructs requirements into a modular directory layout, topological dependency graph, and batches.
2. **Test Generation Agent ($A_{\text{test}}$)**: Generates comprehensive `pytest` test suites (happy path, boundary conditions, edge cases) before any code is written.
3. **Code Generation Agent ($A_{\text{code}}$)**: Synthesizes minimal, robust source code to make all test cases pass using stochastic multi-candidate sampling.
4. **Review Agent ($A_{\text{review}}$)**: Executes tests in an isolated sandbox subprocess, calculates AST quality, computes Bayesian confidence pass rates, and initiates feedback loops if revisions are needed.
5. **Streaming Batch Queues**: Concurrently pipelines batches through bounded `asyncio.Queue` channels so Test, Code, and Review agents work in parallel.

---

## 🎓 Student Guide: 100% Free Resources & Local Setup

This system is built from the ground up for students and researchers with **$0 budget**:

### 1. Offline Mode (Zero Setup, $0.00, No Internet)
Runs completely offline using the built-in rule-and-distribution AST synthesizer:
```bash
python -m tdd_system.cli "Build an asynchronous task queue system with priority scheduling" --provider offline
```

### 2. Local LLM via Ollama ($0.00, Privacy-Preserving)
Run open-source models (Llama 3, Qwen 2.5, DeepSeek R1) locally on your machine:
```bash
# 1. Install and start Ollama (https://ollama.com)
ollama run llama3

# 2. Run TDD system
python -m tdd_system.cli "Build an LRU cache with TTL support" --provider ollama
```

### 3. Free Cloud API Providers
- **Groq Free Tier** (Extremely fast Llama 3.3 70B):
  ```bash
  export GROQ_API_KEY="your-free-groq-key"
  python -m tdd_system.cli "Build a REST API model" --provider groq
  ```
- **Google Gemini Free Tier** (Gemini 1.5 Flash):
  ```bash
  export GEMINI_API_KEY="your-free-gemini-key"
  python -m tdd_system.cli "Build a matrix math library" --provider gemini
  ```
- **OpenRouter Free Tier**:
  ```bash
  export OPENROUTER_API_KEY="your-free-openrouter-key"
  python -m tdd_system.cli "Build an auth system" --provider openrouter
  ```

---

## 🎲 Probabilistic Engine Features

- **Temperature Scheduling & Jitter**: Stochastic sampling exploration around temperature $T \in [0.4, 0.8]$ for test edge-case discovery.
- **Nucleus (Top-p) Sampling**: Controlled candidate generation diversity.
- **Multi-Candidate Selection**: Synthesizes $K$ code candidates in parallel and selects the best candidate based on AST heuristic scoring.
- **Bayesian Expected Pass-Rate**: Beta-Binomial conjugate posterior estimation:
  $$\mathbb{E}[\theta] = \frac{\alpha_0 + k}{\alpha_0 + \beta_0 + n}$$
- **Multi-Factor Composite Quality Scoring**:
  $$S = w_1 \cdot \text{PassRate} + w_2 \cdot \text{StaticQuality} + w_3 \cdot \text{CoverageScore} + w_4 \cdot \text{Confidence}$$

---

## 🚀 Quickstart & Usage

### 1. Run via CLI
```bash
python -m tdd_system.cli "Build an asynchronous task queue system with priority scheduling and retry policies" \
  --provider offline \
  --output-dir ./generated_project
```

### 2. Run Example Demos
```bash
python examples/demo_task_queue.py
python examples/demo_rate_limiter.py
```

### 3. Run Test Suites
```bash
pytest tests -v
```

---

## 📁 Repository Structure

```
example/
├── SPECIFICATION.md          # Formal Spec-Driven Development (SDD) contract
├── README.md                 # System documentation & student guide
├── tdd_system/
│   ├── config.py             # Global configurations & provider keys
│   ├── cli.py                # Rich colored terminal interface
│   ├── models/
│   │   └── schemas.py        # Pydantic/dataclass schemas for pipeline artifacts
│   ├── llm/
│   │   ├── provider.py       # Unified LLM provider (Ollama, Groq, Gemini, Offline)
│   │   └── probabilistic.py  # Probabilistic math, Bayesian scoring, sampling
│   ├── agents/
│   │   ├── base.py           # Abstract agent base class
│   │   ├── orchestrator.py   # Architecture decomposition & batch planning
│   │   ├── test_agent.py     # TDD test suite generation
│   │   ├── code_agent.py     # Code synthesis & multi-candidate selection
│   │   └── review_agent.py   # Isolated sandbox execution & review scoring
│   ├── pipeline/
│   │   ├── queue_manager.py  # Bounded async queues for batch streaming
│   │   └── runner.py         # Concurrent pipeline coordinator
│   ├── executor/
│   │   └── test_runner.py    # Sandbox pytest subprocess execution
│   └── storage/
│       └── repo_builder.py   # Repository file & configuration generator
├── tests/                    # 18 Unit and integration test suites
└── examples/                 # Demo workflows
```

---

## 📄 License
MIT License. Built for students, developers, and autonomous software engineering.
