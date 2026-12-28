"""Probabilistic mathematical modeling, sampling, and Bayesian confidence estimation."""

import math
import random
from typing import Any, Dict, List, Optional, Tuple


def sample_temperature(
    base_temp: float,
    min_temp: float = 0.2,
    max_temp: float = 1.0,
    noise_std: float = 0.08,
    rng: Optional[random.Random] = None,
) -> float:
    """Sample an effective temperature with stochastic jitter around a base temperature."""
    r = rng or random
    noise = r.gauss(0.0, noise_std)
    sampled = base_temp + noise
    return max(min_temp, min(max_temp, sampled))


def bayesian_expected_pass_rate(
    k_passed: int,
    n_total: int,
    alpha_prior: float = 2.0,
    beta_prior: float = 1.0,
) -> float:
    """Compute Bayesian posterior expected pass rate with Beta-Binomial conjugate model.

    E[theta | k, n] = (alpha + k) / (alpha + beta + n)
    """
    if n_total < 0 or k_passed < 0 or k_passed > n_total:
        return 0.0
    return (alpha_prior + k_passed) / (alpha_prior + beta_prior + n_total)


def compute_probabilistic_quality_score(
    pass_rate: float,
    static_quality: float,
    coverage_estimate: float,
    confidence_score: float,
    weights: Optional[Tuple[float, float, float, float]] = None,
) -> float:
    """Compute weighted composite quality score S in [0.0, 1.0]."""
    w1, w2, w3, w4 = weights or (0.50, 0.20, 0.15, 0.15)
    total_w = w1 + w2 + w3 + w4
    w1, w2, w3, w4 = w1 / total_w, w2 / total_w, w3 / total_w, w4 / total_w

    raw_score = (
        w1 * pass_rate
        + w2 * static_quality
        + w3 * coverage_estimate
        + w4 * confidence_score
    )
    return max(0.0, min(1.0, raw_score))


def sample_candidate(
    candidates: List[Any],
    scores: List[float],
    temperature: float = 0.7,
    rng: Optional[random.Random] = None,
) -> Any:
    """Softmax probabilistic sampling among N candidates according to their scores."""
    if not candidates:
        raise ValueError("Cannot sample from empty candidates list.")
    if len(candidates) == 1:
        return candidates[0]

    r = rng or random
    temp = max(1e-4, temperature)
    exp_scores = [math.exp(s / temp) for s in scores]
    sum_exp = sum(exp_scores)
    probs = [es / sum_exp for es in exp_scores]

    # Weighted choice
    cum = 0.0
    u = r.random()
    for cand, p in zip(candidates, probs):
        cum += p
        if u <= cum:
            return cand
    return candidates[-1]


class ProbabilisticEngine:
    """Offline rule-and-distribution based synthesis engine for students / zero-cost mode."""

    def __init__(self, seed: Optional[int] = 42):
        self.rng = random.Random(seed)

    def synthesize_architecture_plan(self, requirement: str) -> Dict[str, Any]:
        """Stochastically generate modular architecture and batch decomposition."""
        req_lower = requirement.lower()

        # Domain classification
        if any(w in req_lower for w in ["weather", "temperature", "forecast", "climate"]):
            return self._plan_weather_api(requirement)
        elif any(w in req_lower for w in ["queue", "scheduler", "task", "job", "worker"]):
            return self._plan_task_queue(requirement)
        elif any(w in req_lower for w in ["rate", "limiter", "token", "bucket", "throttle"]):
            return self._plan_rate_limiter(requirement)
        elif any(w in req_lower for w in ["cache", "lru", "storage", "key", "value"]):
            return self._plan_cache_system(requirement)
        elif any(w in req_lower for w in ["auth", "jwt", "user", "login", "session"]):
            return self._plan_auth_system(requirement)
        elif any(w in req_lower for w in ["graph", "tree", "dijkstra", "search", "algorithm"]):
            return self._plan_graph_algorithms(requirement)
        elif any(w in req_lower for w in ["calculator", "math", "expression", "matrix"]):
            return self._plan_calculator(requirement)
        else:
            return self._plan_generic_modular_service(requirement)

    def _plan_weather_api(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "India Weather Reporting Service and Regional Forecast API",
            "directory_structure": [
                "weather_api/__init__.py",
                "weather_api/models.py",
                "weather_api/service.py",
                "tests/test_models.py",
                "tests/test_service.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "weather_api.models",
                            "file_path": "weather_api/models.py",
                            "test_path": "tests/test_models.py",
                            "description": "Weather data models, city conditions, and temperature unit conversions",
                            "exported_symbols": ["WeatherReport", "CityCondition", "convert_celsius_to_fahrenheit"],
                            "dependencies": [],
                            "interface_contract": "WeatherReport(city, state, temp_celsius, humidity, condition). convert_celsius_to_fahrenheit(c).",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "weather_api.service",
                            "file_path": "weather_api/service.py",
                            "test_path": "tests/test_service.py",
                            "description": "Regional weather aggregation and query service for Indian states & cities",
                            "exported_symbols": ["IndiaWeatherService"],
                            "dependencies": ["weather_api.models"],
                            "interface_contract": "IndiaWeatherService with get_weather(city), list_supported_cities(), get_regional_summary(region).",
                        }
                    ],
                },
            ],
        }

    def _plan_task_queue(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "Asynchronous Task Queue System with Priority Scheduling and Retry Policies",
            "directory_structure": [
                "task_queue/__init__.py",
                "task_queue/models.py",
                "task_queue/scheduler.py",
                "task_queue/worker.py",
                "tests/test_models.py",
                "tests/test_scheduler.py",
                "tests/test_worker.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "task_queue.models",
                            "file_path": "task_queue/models.py",
                            "test_path": "tests/test_models.py",
                            "description": "Task status enums, Task dataclass, and RetryPolicy definition",
                            "exported_symbols": ["TaskStatus", "RetryPolicy", "Task"],
                            "dependencies": [],
                            "interface_contract": "TaskStatus has PENDING, RUNNING, COMPLETED, FAILED. Task has id, name, priority, payload, retries_left, status, and execute().",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "task_queue.scheduler",
                            "file_path": "task_queue/scheduler.py",
                            "test_path": "tests/test_scheduler.py",
                            "description": "Priority-based async task queue and scheduling engine",
                            "exported_symbols": ["TaskScheduler"],
                            "dependencies": ["task_queue.models"],
                            "interface_contract": "TaskScheduler manages tasks with submit(task), get_next(), size(), and cancel(task_id).",
                        },
                        {
                            "module_name": "task_queue.worker",
                            "file_path": "task_queue/worker.py",
                            "test_path": "tests/test_worker.py",
                            "description": "Task worker pool executing scheduled tasks with retry handling",
                            "exported_symbols": ["TaskWorker"],
                            "dependencies": ["task_queue.models", "task_queue.scheduler"],
                            "interface_contract": "TaskWorker has run_task(task), process_batch(scheduler, max_tasks), and stats.",
                        },
                    ],
                },
            ],
        }

    def _plan_rate_limiter(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "Probabilistic Token Bucket and Sliding Window Rate Limiter",
            "directory_structure": [
                "rate_limiter/__init__.py",
                "rate_limiter/bucket.py",
                "rate_limiter/limiter.py",
                "tests/test_bucket.py",
                "tests/test_limiter.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "rate_limiter.bucket",
                            "file_path": "rate_limiter/bucket.py",
                            "test_path": "tests/test_bucket.py",
                            "description": "Token bucket state and refill mechanics",
                            "exported_symbols": ["TokenBucket"],
                            "dependencies": [],
                            "interface_contract": "TokenBucket(capacity, refill_rate) with consume(tokens) and available_tokens.",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "rate_limiter.limiter",
                            "file_path": "rate_limiter/limiter.py",
                            "test_path": "tests/test_limiter.py",
                            "description": "Multi-client rate limiter with per-key buckets and sliding window metrics",
                            "exported_symbols": ["RateLimiter"],
                            "dependencies": ["rate_limiter.bucket"],
                            "interface_contract": "RateLimiter(default_capacity, default_rate) with allow_request(client_id, cost) and reset(client_id).",
                        }
                    ],
                },
            ],
        }

    def _plan_cache_system(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "LRU / TTL In-Memory Cache with Eviction Strategies",
            "directory_structure": [
                "cache_system/__init__.py",
                "cache_system/entry.py",
                "cache_system/lru_cache.py",
                "tests/test_entry.py",
                "tests/test_lru_cache.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "cache_system.entry",
                            "file_path": "cache_system/entry.py",
                            "test_path": "tests/test_entry.py",
                            "description": "Cache Entry container with expiry and hit tracking",
                            "exported_symbols": ["CacheEntry"],
                            "dependencies": [],
                            "interface_contract": "CacheEntry(key, value, ttl=None) with is_expired(), touch(), and hit_count.",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "cache_system.lru_cache",
                            "file_path": "cache_system/lru_cache.py",
                            "test_path": "tests/test_lru_cache.py",
                            "description": "Thread-safe LRU Cache with TTL eviction policy",
                            "exported_symbols": ["LRUCache"],
                            "dependencies": ["cache_system.entry"],
                            "interface_contract": "LRUCache(max_size, default_ttl) with get(key), set(key, value, ttl), delete(key), and stats.",
                        }
                    ],
                },
            ],
        }

    def _plan_auth_system(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "Authentication & Session Token Security System",
            "directory_structure": [
                "auth_system/__init__.py",
                "auth_system/models.py",
                "auth_system/token_manager.py",
                "tests/test_models.py",
                "tests/test_token_manager.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "auth_system.models",
                            "file_path": "auth_system/models.py",
                            "test_path": "tests/test_models.py",
                            "description": "User entity, password hashing, and credentials verification",
                            "exported_symbols": ["User", "hash_password", "verify_password"],
                            "dependencies": [],
                            "interface_contract": "User(username, password_hash, roles). hash_password(plain), verify_password(plain, hash).",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "auth_system.token_manager",
                            "file_path": "auth_system/token_manager.py",
                            "test_path": "tests/test_token_manager.py",
                            "description": "Session token generation, verification, and revocation manager",
                            "exported_symbols": ["TokenManager"],
                            "dependencies": ["auth_system.models"],
                            "interface_contract": "TokenManager(secret_key, ttl) with create_token(user), verify_token(token), revoke(token).",
                        }
                    ],
                },
            ],
        }

    def _plan_graph_algorithms(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "Graph Data Structures and Shortest Path Optimization",
            "directory_structure": [
                "graph_engine/__init__.py",
                "graph_engine/graph.py",
                "graph_engine/algorithms.py",
                "tests/test_graph.py",
                "tests/test_algorithms.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "graph_engine.graph",
                            "file_path": "graph_engine/graph.py",
                            "test_path": "tests/test_graph.py",
                            "description": "Directed and undirected weighted graph representations",
                            "exported_symbols": ["Graph", "Edge"],
                            "dependencies": [],
                            "interface_contract": "Graph(directed=False) with add_vertex(v), add_edge(u, v, weight), get_neighbors(v).",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "graph_engine.algorithms",
                            "file_path": "graph_engine/algorithms.py",
                            "test_path": "tests/test_algorithms.py",
                            "description": "Dijkstra and BFS traversal algorithms",
                            "exported_symbols": ["dijkstra_shortest_path", "breadth_first_search"],
                            "dependencies": ["graph_engine.graph"],
                            "interface_contract": "dijkstra_shortest_path(graph, start, end) returns (distance, path). breadth_first_search(graph, start) returns visited list.",
                        }
                    ],
                },
            ],
        }

    def _plan_calculator(self, requirement: str) -> Dict[str, Any]:
        return {
            "summary": "Mathematical Expression Parser and Matrix Computing Engine",
            "directory_structure": [
                "math_engine/__init__.py",
                "math_engine/parser.py",
                "math_engine/evaluator.py",
                "tests/test_parser.py",
                "tests/test_evaluator.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": "math_engine.parser",
                            "file_path": "math_engine/parser.py",
                            "test_path": "tests/test_parser.py",
                            "description": "Arithmetic tokenizer and AST expression builder",
                            "exported_symbols": ["Token", "tokenize_expression", "parse_expression"],
                            "dependencies": [],
                            "interface_contract": "tokenize_expression(expr) -> list of tokens. parse_expression(tokens) -> AST node.",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": "math_engine.evaluator",
                            "file_path": "math_engine/evaluator.py",
                            "test_path": "tests/test_evaluator.py",
                            "description": "Expression evaluator supporting arithmetic, variables, and error safety",
                            "exported_symbols": ["evaluate_expression", "MathEvaluator"],
                            "dependencies": ["math_engine.parser"],
                            "interface_contract": "evaluate_expression(expr_str, variables=None) -> float/int. MathEvaluator class with stateful context.",
                        }
                    ],
                },
            ],
        }

    def _plan_generic_modular_service(self, requirement: str) -> Dict[str, Any]:
        slug = "".join(c if c.isalnum() else "_" for c in requirement[:18].lower()).strip("_") or "service"
        return {
            "summary": f"Modular Micro-Framework for: {requirement[:60]}",
            "directory_structure": [
                f"{slug}/__init__.py",
                f"{slug}/core.py",
                f"{slug}/manager.py",
                "tests/test_core.py",
                "tests/test_manager.py",
            ],
            "batches": [
                {
                    "batch_id": 1,
                    "modules": [
                        {
                            "module_name": f"{slug}.core",
                            "file_path": f"{slug}/core.py",
                            "test_path": "tests/test_core.py",
                            "description": f"Core domain models and entity definitions for {slug}",
                            "exported_symbols": ["Item", "StatusEnum", "calculate_metrics"],
                            "dependencies": [],
                            "interface_contract": "Item(id, name, score). StatusEnum with ACTIVE, INACTIVE. calculate_metrics(items) returns dict of stats.",
                        }
                    ],
                },
                {
                    "batch_id": 2,
                    "modules": [
                        {
                            "module_name": f"{slug}.manager",
                            "file_path": f"{slug}/manager.py",
                            "test_path": "tests/test_manager.py",
                            "description": f"Manager service orchestrating operations for {slug}",
                            "exported_symbols": ["ServiceManager"],
                            "dependencies": [f"{slug}.core"],
                            "interface_contract": "ServiceManager with register_item(item), get_item(id), list_all(), and summary_report().",
                        }
                    ],
                },
            ],
        }
