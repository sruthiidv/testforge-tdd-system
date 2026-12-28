"""LLM integration and probabilistic modeling module."""

from tdd_system.llm.probabilistic import (
    ProbabilisticEngine,
    bayesian_expected_pass_rate,
    compute_probabilistic_quality_score,
    sample_candidate,
    sample_temperature,
)
from tdd_system.llm.provider import (
    GeminiProvider,
    GroqProvider,
    HuggingFaceProvider,
    LLMProvider,
    OfflineProbabilisticProvider,
    OllamaProvider,
    OpenRouterProvider,
    get_provider,
)

__all__ = [
    "GeminiProvider",
    "GroqProvider",
    "HuggingFaceProvider",
    "LLMProvider",
    "OfflineProbabilisticProvider",
    "OllamaProvider",
    "OpenRouterProvider",
    "ProbabilisticEngine",
    "bayesian_expected_pass_rate",
    "compute_probabilistic_quality_score",
    "get_provider",
    "sample_candidate",
    "sample_temperature",
]
