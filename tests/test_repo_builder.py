"""Unit tests for RepoBuilder."""

import tempfile
from pathlib import Path
from tdd_system.models.schemas import CodeModule, ModuleSpec, ProjectPlan, RequirementSpec, TestModule
from tdd_system.pipeline.queue_manager import BatchQueueItem
from tdd_system.storage.repo_builder import RepoBuilder


def test_repo_builder_writes_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        builder = RepoBuilder(base_output_dir=tmpdir)

        req = RequirementSpec(description="Test Repo Requirement")
        plan = ProjectPlan(
            requirement=req,
            architecture_summary="Test Summary",
            directory_structure=["mod/a.py", "tests/test_a.py"],
            batches=[],
            total_modules=1,
        )

        mod_spec = ModuleSpec(
            module_name="mod.a",
            file_path="mod/a.py",
            test_path="tests/test_a.py",
            description="Module A",
        )
        code_mod = CodeModule(
            module_name="mod.a",
            file_path="mod/a.py",
            code="def foo(): return 42\n",
        )
        test_mod = TestModule(
            module_name="mod.a",
            test_file_path="tests/test_a.py",
            target_file_path="mod/a.py",
            test_code="def test_foo(): assert True\n",
        )

        item = BatchQueueItem(
            batch_id=1,
            module_spec=mod_spec,
            code_module=code_mod,
            test_module=test_mod,
        )

        summary = builder.build_repository(plan=plan, approved_items=[item])

        out_path = Path(tmpdir)
        assert (out_path / "mod/a.py").exists()
        assert (out_path / "tests/test_a.py").exists()
        assert (out_path / "README.md").exists()
        assert (out_path / "pyproject.toml").exists()
        assert "mod/a.py" in summary["written_files"]
