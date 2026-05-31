"""
Base Agent - Foundation class for all agents in the ecosystem.
Provides shared workflow, tool access, and workspace management.
"""
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path

from ..tools.ollama_client import OllamaClient
from ..tools.workspace import AgentWorkspace
from ..tools.web_search import WebSearch

class BaseAgent:
    """Base class for all agents in the ecosystem."""

    def __init__(self, agent_type: str, name: str, description: str):
        self.agent_type = agent_type
        self.name = name
        self.description = description
        self.workspace = AgentWorkspace(agent_type)
        self.ollama = OllamaClient()
        self.web_search = WebSearch()

        # Agent state
        self.status = "idle"  # idle, thinking, working, done, error
        self.history: List[Dict] = []
        self.current_task: Optional[str] = None
        self.model = OllamaClient.get_model_for_agent(agent_type)

        # Workflow definition - to be overridden by subclasses
        self.workflow_steps: List[Dict] = []

        # Tool registry - available tools for this agent
        self.tools: Dict[str, Callable] = {
            "write_file": self.workspace.write_file,
            "read_file": self.workspace.read_file,
            "list_files": self.workspace.list_files,
            "save_output": self.workspace.save_output,
            "search_web": self.web_search.search,
            "extract_web": self.web_search.extract_text,
        }

    async def think(self, prompt: str, system_override: str = None) -> str:
        """Send a prompt to the LLM and get a response."""
        self.status = "thinking"
        system = system_override or self._get_system_prompt()

        result = await self.ollama.generate(
            prompt=prompt,
            model=self.model,
            system_prompt=system,
            max_tokens=2048,
            temperature=0.7
        )

        self.status = "idle"
        text = result.get("text", "")
        if result.get("error"):
            text = f"[AI Error: {result['error']}]"

        # Save to history
        self.history.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now().isoformat()
        })
        self.history.append({
            "role": "assistant",
            "content": text,
            "timestamp": datetime.now().isoformat()
        })

        return text

    def _get_system_prompt(self) -> str:
        """Get the system prompt for this agent. Override in subclasses."""
        return f"""You are {self.name}, an AI agent in the Agent Ecosystem.
Your role: {self.description}
You have access to tools. When you want to use a tool, output a JSON object:
{{"tool":"tool_name","args":{{...}}}}
Available tools: {', '.join(self.tools.keys())}
For normal responses, just reply naturally."""

    async def run_workflow(self, topic: str) -> Dict:
        """Run the agent's default workflow."""
        self.status = "working"
        self.current_task = topic
        results = []

        for step in self.workflow_steps:
            step_name = step["name"]
            prompt_template = step["prompt"]
            prompt = prompt_template.format(topic=topic)

            step_result = await self.think(prompt)
            results.append({
                "step": step_name,
                "result": step_result
            })

            # Save intermediate outputs
            self.workspace.save_memory(f"step_{step_name}", {
                "topic": topic,
                "result": step_result[:500]
            })

        self.status = "done"

        # Save final output
        final = "\n\n".join([r["result"] for r in results])
        self.workspace.save_output(
            name=f"{self.agent_type}_{topic}",
            content=final,
            metadata={
                "agent": self.agent_type,
                "topic": topic,
                "steps": len(results),
                "completed_at": datetime.now().isoformat()
            }
        )

        return {
            "agent": self.agent_type,
            "topic": topic,
            "steps_completed": len(results),
            "summary": final[:500] + "...",
            "saved_to": str(self.workspace.outputs_dir)
        }

    async def process_message(self, message: str) -> Dict:
        """Process a user message and return a response."""
        # Check if message contains tool commands
        response_text = await self.think(message)
        return {
            "agent": self.agent_type,
            "response": response_text,
            "status": self.status
        }

    def get_status(self) -> Dict:
        """Get current agent status."""
        return {
            "type": self.agent_type,
            "name": self.name,
            "status": self.status,
            "current_task": self.current_task,
            "history_count": len(self.history),
            "workspace": self.workspace.get_workspace_info(),
            "model": self.model,
            "tools": list(self.tools.keys())
        }

    def get_workflow_progress(self) -> Dict:
        """Get current workflow progress."""
        completed = []
        for step in self.workflow_steps:
            state = self.workspace.load_memory(f"step_{step['name']}")
            completed.append({
                "name": step["name"],
                "description": step.get("description", ""),
                "completed": state is not None
            })
        return {
            "agent": self.agent_type,
            "total_steps": len(self.workflow_steps),
            "steps": completed
        }