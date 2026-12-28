"""Unit tests for data models, serialization, and schemas."""

from tdd_system.models.schemas import (
    CodeModule,
    ExecutionResult,
    ModuleBatch,
    ModuleSpec,
    PipelineEvent,
    PipelineReport,
    ProjectPlan,
    RequirementSpec,
    ReviewReport,
    ReviewScore,
    TestCaseSpec,
    TestModule,
)


def test_requirement_spec():
    req = RequirementSpec(
        description="Build an LRU cache",
        constraints=["memory limit 100MB"],
    )
    d = req.to_dict()
    assert d["description"] == "Build an LRU cache"
    assert d["constraints"] == ["memory limit 100MB"]


def test_module_spec_and_batch():
    spec = ModuleSpec(
        module_name="test_mod",
        file_path="src/test_mod.py",
        test_path="tests/test_mod.py",
        description="A test module",
        exported_symbols=["func1"],
    )
    batch = ModuleBatch(batch_id=1, modules=[spec])
    assert len(batch.modules) == 1
    assert batch.modules[0].exported_symbols == ["func1"]


def test_execution_result_pass_rate():
    res = ExecutionResult(
        passed=True,
        total_tests=10,
        passed_tests=8,
        failed_tests=2,
    )
    assert res.pass_rate == 0.8

    res_empty = ExecutionResult(
        passed=False,
        total_tests=0,
        passed_tests=0,
        failed_tests=0,
    )
    assert res_empty.pass_rate == 0.0


def test_review_report():
    score = ReviewScore(1.0, 0.9, 0.8, 0.9, 0.92)
    report = ReviewReport(
        module_name="mod_x",
        approved=True,
        score=score,
        feedback="Looks good",
        retry_count=0,
    )
    assert report.approved is True
    assert report.score.overall_score == 0.92
