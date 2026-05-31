"""
Agent Workspace - Manages file storage and retrieval for each agent.
Each agent gets its own isolated workspace for simultaneous operation.
"""
import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

BASE_WORKSPACES = Path(__file__).parent.parent.parent / "workspaces"

class AgentWorkspace:
    """Manages an agent's dedicated workspace for file storage."""

    def __init__(self, agent_type: str):
        self.agent_type = agent_type
        self.workspace_dir = BASE_WORKSPACES / agent_type
        self.outputs_dir = self.workspace_dir / "_outputs"
        self.memory_dir = self.workspace_dir / "_memory"
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.outputs_dir.mkdir(parents=True, exist_ok=True)
        self.memory_dir.mkdir(parents=True, exist_ok=True)

    def read_file(self, path: str) -> Optional[str]:
        """Read a file from the agent's workspace."""
        full_path = self.workspace_dir / path
        if not full_path.exists() or not full_path.is_file():
            return None
        return full_path.read_text(encoding="utf-8", errors="replace")

    def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """Write content to a file in the agent's workspace."""
        full_path = self.workspace_dir / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")
        return {
            "path": str(full_path.relative_to(self.workspace_dir)),
            "size": len(content),
            "saved_at": datetime.now().isoformat()
        }

    def save_output(self, name: str, content: str, metadata: Dict = None) -> Dict:
        """Save a completed work product with metadata."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = name.replace(" ", "_").lower()
        filename = f"{timestamp}_{safe_name}.md"
        full_content = content
        if metadata:
            meta_block = "---\n" + json.dumps(metadata, indent=2) + "\n---\n\n"
            full_content = meta_block + content
        return self.write_file(f"_outputs/{filename}", full_content)

    def list_files(self, subdir: str = "") -> List[Dict]:
        """List all files in a workspace subdirectory."""
        target = self.workspace_dir / subdir if subdir else self.workspace_dir
        if not target.exists():
            return []
        files = []
        for f in target.iterdir():
            if f.is_file() and not f.name.startswith("."):
                files.append({
                    "name": f.name,
                    "size": f.stat().st_size,
                    "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                    "path": str(f.relative_to(self.workspace_dir))
                })
        return sorted(files, key=lambda x: x["name"])

    def save_memory(self, key: str, data: Any) -> None:
        """Save structured data to agent memory (JSON)."""
        mem_file = self.memory_dir / f"{key}.json"
        mem_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load_memory(self, key: str) -> Optional[Any]:
        """Load structured data from agent memory."""
        mem_file = self.memory_dir / f"{key}.json"
        if not mem_file.exists():
            return None
        return json.loads(mem_file.read_text(encoding="utf-8"))

    def delete_file(self, path: str) -> bool:
        """Delete a file from the workspace."""
        full_path = self.workspace_dir / path
        if full_path.exists() and full_path.is_file():
            full_path.unlink()
            return True
        return False

    def get_workspace_info(self) -> Dict:
        """Get workspace statistics."""
        total_size = 0
        file_count = 0
        for f in self.workspace_dir.rglob("*"):
            if f.is_file() and not f.name.startswith("."):
                total_size += f.stat().st_size
                file_count += 1
        return {
            "agent": self.agent_type,
            "path": str(self.workspace_dir),
            "file_count": file_count,
            "total_size_bytes": total_size,
            "created": datetime.fromtimestamp(
                self.workspace_dir.stat().st_mtime
            ).isoformat()
        }

    def store_workflow_state(self, workflow_name: str, state: Dict) -> None:
        """Store the current state of a workflow."""
        self.save_memory(f"workflow_{workflow_name}", state)

    def load_workflow_state(self, workflow_name: str) -> Optional[Dict]:
        """Load the saved state of a workflow."""
        return self.load_memory(f"workflow_{workflow_name}")