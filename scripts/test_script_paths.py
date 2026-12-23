import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_workflow_scripts_exist():
    """Every script the workflows run from .agent-workflows exists in the repo."""
    paths = {
        path
        for workflow in (ROOT / ".github").rglob("*.yml")
        for path in re.findall(r"\.agent-workflows/(\S+\.py)", workflow.read_text())
    }
    assert sorted(p for p in paths if not (ROOT / p).is_file()) == []
