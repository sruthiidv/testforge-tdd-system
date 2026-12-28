"""Generates production-ready repository layout, files, configs, and documentation."""

import logging
from pathlib import Path
from typing import Any, Dict, List

from tdd_system.models.schemas import ProjectPlan
from tdd_system.pipeline.queue_manager import BatchQueueItem

logger = logging.getLogger("tdd_system.repo_builder")


class RepoBuilder:
    """Writes all approved code modules, tests, configuration, and documentation to disk."""

    def __init__(self, base_output_dir: str = "./generated_project"):
        self.base_output_dir = Path(base_output_dir)

    def build_repository(
        self,
        plan: ProjectPlan,
        approved_items: List[BatchQueueItem],
    ) -> Dict[str, Any]:
        """Materialize project directory tree, source files, tests, and metadata."""
        out_root = self.base_output_dir
        out_root.mkdir(parents=True, exist_ok=True)

        written_files = []

        # 1. Write Code and Test files
        for item in approved_items:
            # Code file
            if item.code_module:
                src_path = out_root / item.code_module.file_path
                src_path.parent.mkdir(parents=True, exist_ok=True)
                src_path.write_text(item.code_module.code, encoding="utf-8")
                self._ensure_init_files(src_path.parent, out_root)
                written_files.append(str(src_path.relative_to(out_root)))

            # Test file
            if item.test_module:
                test_path = out_root / item.test_module.test_file_path
                test_path.parent.mkdir(parents=True, exist_ok=True)
                test_path.write_text(item.test_module.test_code, encoding="utf-8")
                self._ensure_init_files(test_path.parent, out_root)
                written_files.append(str(test_path.relative_to(out_root)))

        # 2. Write README.md
        readme_path = out_root / "README.md"
        readme_content = self._generate_readme(plan, approved_items)
        readme_path.write_text(readme_content, encoding="utf-8")
        written_files.append("README.md")

        # 3. Write pyproject.toml & requirements.txt
        req_path = out_root / "requirements.txt"
        req_content = "pytest>=7.0.0\npytest-asyncio>=0.20.0\n"
        req_path.write_text(req_content, encoding="utf-8")
        written_files.append("requirements.txt")

        pyproject_path = out_root / "pyproject.toml"
        pyproject_content = (
            "[build-system]\n"
            'requires = ["setuptools>=61.0"]\n'
            'build-backend = "setuptools.build_meta"\n\n'
            "[project]\n"
            f'name = "tdd-generated-project"\n'
            f'version = "0.1.0"\n'
            f'description = "{plan.architecture_summary}"\n'
            'readme = "README.md"\n'
            'requires-python = ">=3.9"\n'
            'dependencies = ["pytest"]\n\n'
            "[tool.pytest.ini_options]\n"
            'pythonpath = ["."]\n'
            'testpaths = ["tests"]\n'
            'python_files = ["test_*.py"]\n'
        )
        pyproject_path.write_text(pyproject_content, encoding="utf-8")
        written_files.append("pyproject.toml")

        return {
            "output_directory": str(out_root.resolve()),
            "written_files": written_files,
            "total_modules": len(approved_items),
        }

    def _ensure_init_files(self, dir_path: Path, root_path: Path) -> None:
        """Create __init__.py markers in package directories."""
        curr = dir_path
        while curr >= root_path:
            init_file = curr / "__init__.py"
            if not init_file.exists():
                try:
                    init_file.write_text('"""Package initialization."""\n', encoding="utf-8")
                except Exception:
                    pass
            if curr == root_path:
                break
            curr = curr.parent

    def _generate_readme(
        self,
        plan: ProjectPlan,
        approved_items: List[BatchQueueItem],
    ) -> str:
        """Create clear markdown documentation for the generated project."""
        lines = [
            f"# {plan.architecture_summary}",
            "",
            "## Requirement",
            f"> {plan.requirement.description}",
            "",
            "## Architecture Overview",
            "This project was automatically engineered using the **Probabilistic TDD Multi-Agent System**.",
            "Development followed strict Test-Driven Development (TDD) with parallel batch pipelining across Test, Code, and Review agents.",
            "",
            "## Modules & Verification Summary",
            "| Module | File | Test Suite | Score | Status |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]

        for item in approved_items:
            score_str = f"{item.review_report.score.overall_score:.2f}" if item.review_report else "1.00"
            status_str = "✅ Approved" if (item.review_report and item.review_report.approved) else "⚠️ Generated"
            lines.append(
                f"| `{item.module_spec.module_name}` | `{item.module_spec.file_path}` | `{item.module_spec.test_path}` | {score_str} | {status_str} |"
            )

        lines.extend([
            "",
            "## How to Run Tests",
            "Install test dependencies and run pytest:",
            "```bash",
            "pip install -r requirements.txt",
            "pytest -v",
            "```",
            "",
            "---",
            "*Generated by Probabilistic TDD Multi-Agent System.*",
        ])

        return "\n".join(lines)
