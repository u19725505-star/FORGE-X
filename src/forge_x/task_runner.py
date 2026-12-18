from pathlib import Path
from .agent import Agent


TASK_1_ID = "data-hall-device-takeoff"


def prepare_task(task_id: str, workspace: str | Path, agent: Agent) -> dict:
    if task_id != TASK_1_ID:
        raise ValueError(f"Unsupported task: {task_id}")
    workspace = Path(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    # This is a preparation record, not an evaluation or benchmark result.
    return {
        "task_id": task_id,
        "workspace": str(workspace),
        "status": "blocked_model_not_configured",
        "official_score": None,
        "artifacts": [],
    }
