"""Unit tests for probabilistic math, sampling, and Bayesian confidence scoring."""

import random
import pytest
from tdd_system.llm.probabilistic import (
    ProbabilisticEngine,
    bayesian_expected_pass_rate,
    compute_probabilistic_quality_score,
    sample_candidate,
    sample_temperature,
)


def test_sample_temperature():
    rng = random.Random(42)
    # Sample multiple times and verify boundaries
    for _ in range(20):
        t = sample_temperature(base_temp=0.7, min_temp=0.2, max_temp=1.0, noise_std=0.05, rng=rng)
        assert 0.2 <= t <= 1.0


def test_bayesian_expected_pass_rate():
    # Prior alpha=2, beta=1
    # 0 tests passed out of 0: (2 + 0) / (2 + 1 + 0) = 2/3 ≈ 0.6667
    assert pytest.approx(bayesian_expected_pass_rate(0, 0), rel=1e-3) == 2.0 / 3.0

    # 5 tests passed out of 5: (2 + 5) / (2 + 1 + 5) = 7/8 = 0.875
    assert pytest.approx(bayesian_expected_pass_rate(5, 5), rel=1e-3) == 0.875

    # 0 passed out of 5: (2 + 0) / (2 + 1 + 5) = 2/8 = 0.25
    assert pytest.approx(bayesian_expected_pass_rate(0, 5), rel=1e-3) == 0.25

    # Invalid input handling
    assert bayesian_expected_pass_rate(-1, 5) == 0.0
    assert bayesian_expected_pass_rate(6, 5) == 0.0


def test_compute_probabilistic_quality_score():
    score = compute_probabilistic_quality_score(
        pass_rate=1.0,
        static_quality=1.0,
        coverage_estimate=1.0,
        confidence_score=1.0,
    )
    assert pytest.approx(score, rel=1e-3) == 1.0

    score_low = compute_probabilistic_quality_score(
        pass_rate=0.0,
        static_quality=0.5,
        coverage_estimate=0.5,
        confidence_score=0.5,
    )
    assert score_low < 0.5


def test_sample_candidate():
    candidates = ["cand_A", "cand_B", "cand_C"]
    scores = [0.1, 0.9, 0.2]
    rng = random.Random(42)
    chosen = sample_candidate(candidates, scores, temperature=0.1, rng=rng)
    assert chosen == "cand_B"

    # Single candidate edge case
    assert sample_candidate(["only_one"], [1.0]) == "only_one"

    # Empty candidate error
    with pytest.raises(ValueError):
        sample_candidate([], [])


def test_probabilistic_engine_synthesis():
    engine = ProbabilisticEngine(seed=42)
    plan_queue = engine.synthesize_architecture_plan("build an async task queue")
    assert "batches" in plan_queue
    assert len(plan_queue["batches"]) >= 2
    assert "directory_structure" in plan_queue

    plan_limiter = engine.synthesize_architecture_plan("build a rate limiter")
    assert "batches" in plan_limiter
    assert len(plan_limiter["batches"]) >= 2
