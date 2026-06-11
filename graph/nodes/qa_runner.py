"""QA runner node - runs real pytest."""

import asyncio
import logging
import tempfile
from pathlib import Path

from graph.state import PipelineState, QAResults

logger = logging.getLogger(__name__)


def run(state: PipelineState) -> PipelineState:
    """Run real pytest as subprocess."""
    if not state.generated_files:
        raise ValueError("No generated files to test")

    state.qa_iteration += 1

    # Write files to temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Write generated files
        for f in state.generated_files:
            (tmp / f.path).parent.mkdir(parents=True, exist_ok=True)
            (tmp / f.path).write_text(f.content)

        # Write tests
        for t in state.test_cases:
            (tmp / t.file_path).parent.mkdir(parents=True, exist_ok=True)
            (tmp / t.file_path).write_text(t.content)

        # Run pytest
        result = asyncio.run(run_tests(tmp))
        state.qa_results.append(result)

    return state


async def run_tests(tmpdir: Path) -> QAResults:
    """Run pytest in subprocess."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "pytest",
            str(tmpdir),
            "-v",
            "--tb=short",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()

        # Parse output
        output = stdout.decode() + stderr.decode()

        # Simple parsing - in production would use pytest-json-report
        passed = output.count(" PASSED")
        failed = output.count(" FAILED")
        errors = output.count(" ERROR")

        failed_details = []
        if failed > 0 or errors > 0:
            for line in output.split("\n"):
                if "FAILED" in line or "ERROR" in line:
                    failed_details.append({"output": line})

        return QAResults(passed=passed, failed=failed, errors=errors, failed_test_details=failed_details)
    except FileNotFoundError:
        logger.warning("pytest not installed")
        return QAResults(passed=0, failed=0, errors=0)


__all__ = ["run"]