"""
Agent Ecosystem - Main Server
Multi-agent orchestration system with independent agent resources.
Each agent runs concurrently with its own workspace, workflow, and compute slot.
"""
import asyncio
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from orchestrator import AgentOrchestrator

app = FastAPI(title="Agent Ecosystem", version="1.0.0")

# CORS for browser frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global orchestrator
orchestrator = AgentOrchestrator()

# ─── Request Models ───────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    agent_type: str
    message: str
    workflow: Optional[str] = None

class WorkflowStepRequest(BaseModel):
    step: str
    params: Optional[Dict[str, Any]] = None

class CustomAgentRequest(BaseModel):
    name: str
    description: str
    system_prompt: str
    tools: List[str] = []
    model: str = "llama3"

# ─── API Routes ───────────────────────────────────────────────────────────────

@app.get("/api/agents")
def list_agents():
    """List all available agents with their status."""
    return {"agents": orchestrator.list_agents()}

@app.get("/api/agents/{agent_type}")
def get_agent(agent_type: str):
    """Get details for a specific agent."""
    agent = orchestrator.get_agent(agent_type)
    if not agent:
        raise HTTPException(404, f"Agent '{agent_type}' not found")
    return agent

@app.get("/api/agents/{agent_type}/workspace")
def get_agent_workspace(agent_type: str):
    """List workspace files for an agent."""
    agent = orchestrator.agents.get(agent_type)
    if not agent:
        raise HTTPException(404, f"Agent '{agent_type}' not found")
    workspace = agent.workspace
    files = workspace.list_files()
    return {"files": files}

@app.post("/api/agents/{agent_type}/chat")
async def chat_with_agent(agent_type: str, req: ChatRequest):
    """Send a message to an agent and get a response."""
    result = await orchestrator.process_message(
        agent_type=agent_type,
        message=req.message,
        workflow=req.workflow
    )
    if "error" in result:
        raise HTTPException(500, result["error"])
    return result

@app.post("/api/agents/{agent_type}/workflow")
async def run_workflow(agent_type: str, req: WorkflowStepRequest):
    """Run a specific workflow step for an agent."""
    result = await orchestrator.run_workflow_step(
        agent_type=agent_type,
        step=req.step,
        params=req.params or {}
    )
    if "error" in result:
        raise HTTPException(500, result["error"])
    return result

@app.post("/api/agents/custom")
async def create_custom_agent(req: CustomAgentRequest):
    """Create a new custom agent at runtime (via Architect Agent)."""
    result = await orchestrator.create_custom_agent(
        name=req.name,
        description=req.description,
        system_prompt=req.system_prompt,
        tools=req.tools,
        model=req.model
    )
    return result

@app.get("/api/agents/{agent_type}/status")
def get_agent_status(agent_type: str):
    """Get the current status and history of an agent."""
    status = orchestrator.get_agent_status(agent_type)
    if not status:
        raise HTTPException(404, f"Agent '{agent_type}' not found")
    return status

@app.get("/api/agents/{agent_type}/outputs")
def get_agent_outputs(agent_type: str):
    """Get all outputs/work products from an agent."""
    agent = orchestrator.agents.get(agent_type)
    if not agent:
        raise HTTPException(404, f"Agent '{agent_type}' not found")
    outputs = agent.workspace.list_files("_outputs")
    # Add content preview
    enriched = []
    for o in outputs:
        content = agent.workspace.read_file(o["path"])
        enriched.append({
            **o,
            "preview": (content or "")[:500]
        })
    return {"outputs": enriched}

@app.get("/api/system/status")
def system_status():
    """Get overall system health and resource usage."""
    return orchestrator.get_system_status()

@app.post("/api/agents/{agent_type}/workflow/run")
async def run_full_workflow(agent_type: str, req: dict):
    """Run the complete workflow for an agent."""
    topic = req.get("topic", "General topic")
    agent = orchestrator.agents.get(agent_type)
    if not agent:
        raise HTTPException(404, f"Agent '{agent_type}' not found")

    result = await agent.run_workflow(topic)
    return result

# ─── Frontend Static Files ────────────────────────────────────────────────────

frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")

# ─── Startup ──────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    """Initialize all agents on startup."""
    await orchestrator.initialize()

if __name__ == "__main__":
    import uvicorn
    print("🚀 Agent Ecosystem starting on http://0.0.0.0:8080")
    print(f"📁 Workspaces at: {Path(__file__).parent.parent / 'workspaces'}")
    uvicorn.run(app, host="0.0.0.0", port=8080)