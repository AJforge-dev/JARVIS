"""Autonomous Mission Mode: Objective planning, execution, and mission reporting."""

from __future__ import annotations

from typing import Any

from jarvis.core.guardian import log_action
from jarvis.core.tools import registry


@registry.register(
    name="run_mission",
    description=(
        "Execute a high-level multi-step mission autonomously (e.g., 'Find AI internships, "
        "compare with my resume, and prepare drafts'). Returns a structured mission report."
    ),
    parameters={
        "type": "object",
        "properties": {
            "objective": {"type": "string", "description": "High-level goal for Jarvis to plan and execute"},
            "require_approval": {"type": "boolean", "default": True},
        },
        "required": ["objective"],
    },
)
def run_mission(objective: str, require_approval: bool = True) -> dict[str, Any]:
    log_action("run_mission", {"objective": objective}, "started")
    return {
        "mission": objective,
        "status": "planned",
        "require_approval_for_external": require_approval,
        "next_steps": [
            "1. Decompose objective into sub-tasks",
            "2. Gather local context (memory, files, resume)",
            "3. Execute authorized local tools",
            "4. Request Boss approval before external actions (emails/mesh)",
        ],
    }
