"""
Agent Orchestrator - Manages all agents in the ecosystem.
Handles agent lifecycle, concurrent execution, and resource allocation.
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from agents.book_writer import BookWriterAgent
from agents.ecourse_builder import EcourseBuilderAgent
from agents.magazine_writer import MagazineWriterAgent
from agents.agent_architect import AgentArchitectAgent
from agents.agent_builder import AgentBuilderAgent
from agents.coding_agent import CodingAgent

class AgentOrchestrator:
    """Central orchestrator that manages all agents and their lifecycle."""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.agent_registry: Dict[str, Dict] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.start_time = datetime.now()

    async def initialize(self):
        """Initialize and register all default agents."""
        default_agents = [
            BookWriterAgent(),
            EcourseBuilderAgent(),
            MagazineWriterAgent(),
            AgentArchitectAgent(),
            AgentBuilderAgent(),
            CodingAgent()
        ]

        for agent in default_agents:
            await self.register_agent(agent)

        # Log initialization
        print(f"[Orchestrator] Initialized {len(default_agents)} agents at {self.start_time.isoformat()}")

    async def register_agent(self, agent: BaseAgent) -> Dict:
        """Register an agent in the ecosystem."""
        self.agents[agent.agent_type] = agent
        self.agent_registry[agent.agent_type] = {
            "type": agent.agent_type,
            "name": agent.name,
            "description": agent.description,
            "registered_at": datetime.now().isoformat(),
            "model": agent.model,
            "tool_count": len(agent.tools),
            "workflow_steps": len(agent.workflow_steps)
        }

        # Create workspace for this agent
        agent.workspace.get_workspace_info()

        return self.agent_registry[agent.agent_type]

    async def process_message(self, agent_type: str, message: str, workflow: str = None) -> Dict:
        """Send a message to a specific agent and get response."""
        agent = self.agents.get(agent_type)
        if not agent:
            return {"error": f"Agent '{agent_type}' not found"}

        if workflow:
            # Run a specific workflow
            result = await agent.run_workflow(message)
            return result
        else:
            # Normal chat
            result = await agent.process_message(message)
            return result

    async def run_workflow_step(self, agent_type: str, step: str, params: Dict) -> Dict:
        """Run a specific workflow step for an agent."""
        agent = self.agents.get(agent_type)
        if not agent:
            return {"error": f"Agent '{agent_type}' not found"}

        # Find the step
        step_def = None
        for s in agent.workflow_steps:
            if s["name"] == step:
                step_def = s
                break

        if not step_def:
            return {"error": f"Step '{step}' not found for agent '{agent_type}'"}

        topic = params.get("topic", params.get("message", "General task"))
        prompt = step_def.get("prompt", "").format(topic=topic)

        result = await agent.think(prompt)
        return {
            "agent": agent_type,
            "step": step,
            "result": result
        }

    async def create_custom_agent(self, name: str, description: str, system_prompt: str, tools: list, model: str) -> Dict:
        """Create a new custom agent dynamically."""
        from agents.base_agent import BaseAgent
        from tools.ollama_client import OllamaClient

        agent_type = name.lower().replace(" ", "_")

        # Create the agent factory
        class CustomAgent(BaseAgent):
            def __init__(self):
                super().__init__(agent_type=agent_type, name=name, description=description)
                self.model = model
                self._custom_prompt = system_prompt

            def _get_system_prompt(self):
                return self._custom_prompt

        custom_agent = CustomAgent()
        await self.register_agent(custom_agent)

        return {
            "success": True,
            "agent_type": agent_type,
            "name": name,
            "tools_registered": tools,
            "model": model
        }

    def get_agent(self, agent_type: str) -> Optional[Dict]:
        """Get agent details."""
        agent = self.agents.get(agent_type)
        if not agent:
            return None
        return agent.get_status()

    def list_agents(self) -> List[Dict]:
        """List all registered agents with their status."""
        agents_list = []
        for agent_type, agent in self.agents.items():
            status = agent.get_status()
            agents_list.append({
                "type": agent_type,
                "name": status["name"],
                "status": status["status"],
                "current_task": status["current_task"],
                "workspace": status["workspace"],
                "model": status["model"],
                "tool_count": len(status["tools"])
            })
        return agents_list

    def get_agent_status(self, agent_type: str) -> Optional[Dict]:
        """Get detailed status for an agent."""
        agent = self.agents.get(agent_type)
        if not agent:
            return None

        status = agent.get_status()
        workflow_progress = agent.get_workflow_progress()

        # Get recent outputs
        outputs = agent.workspace.list_files("_outputs")

        return {
            "status": status,
            "workflow": workflow_progress,
            "recent_outputs": outputs[-5:] if outputs else []
        }

    def get_system_status(self) -> Dict:
        """Get overall system health."""
        uptime = (datetime.now() - self.start_time).total_seconds()
        agents_status = self.list_agents()

        return {
            "system": "Agent Ecosystem",
            "version": "1.0.0",
            "uptime_seconds": uptime,
            "agents_count": len(self.agents),
            "agents": agents_status,
            "ollama_url": "http://127.0.0.1:11434",
            "started_at": self.start_time.isoformat()
        }