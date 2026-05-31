"""
🏗️ Agent Architect - Designs agent architectures, platforms, and systems.
This is the strategic agent that plans entire agent ecosystems.
"""
from .base_agent import BaseAgent

class AgentArchitectAgent(BaseAgent):
    """Agent specialized in designing agent architectures and platforms."""

    def __init__(self):
        super().__init__(
            agent_type="agent_architect",
            name="🏗️ Agent Architect",
            description="Master architect who designs elaborate agent plans, resources, tools, platforms, and entire agent ecosystems. Creates blueprints for agent systems."
        )

        self.workflow_steps = [
            {
                "name": "requirements",
                "description": "Gather and analyze requirements",
                "prompt": """Analyze the requirements for an agent system about: {topic}

Document:
- System purpose and goals
- Required agent roles and responsibilities
- Key capabilities each agent needs
- Integration requirements
- Resource requirements
- Performance and scaling needs"""
            },
            {
                "name": "architecture_design",
                "description": "Design the system architecture",
                "prompt": """Design a complete agent architecture for: {topic}

Create:
- System architecture diagram (text-based)
- Agent interaction patterns
- Communication protocols between agents
- Data flow and storage design
- Tool sharing and resource allocation
- Security and access control model"""
            },
            {
                "name": "agent_specs",
                "description": "Define detailed agent specifications",
                "prompt": """Define detailed specifications for each agent in the: {topic} system

For each agent specify:
- Agent name and role
- System prompt and behavior rules
- Required tools and capabilities
- Input/output formats
- Workflow and state machine
- Resource requirements (memory, compute, storage)
- Dependencies on other agents"""
            },
            {
                "name": "platform_design",
                "description": "Design the agent platform",
                "prompt": """Design the agent platform infrastructure for: {topic}

Include:
- Platform architecture and components
- Agent lifecycle management
- Resource allocation strategy
- Monitoring and logging system
- Error handling and recovery
- Scaling and load balancing
- API design for agent interaction"""
            },
            {
                "name": "implementation_plan",
                "description": "Create implementation roadmap",
                "prompt": """Create a detailed implementation plan for: {topic}

Include:
- Phase 1: Core infrastructure
- Phase 2: Agent development (priority order)
- Phase 3: Integration and testing
- Phase 4: Deployment and monitoring
- Timeline estimates
- Resource requirements
- Risk assessment and mitigation"""
            }
        ]

        self.tools["generate_blueprint"] = self._generate_blueprint
        self.tools["design_workflow"] = self._design_workflow

    def _generate_blueprint(self, system_name: str, agents: list):
        """Generate an architecture blueprint document."""
        blueprint = f"""# {system_name} - Agent Architecture Blueprint

## System Overview

## Agent Registry
"""
        for agent in agents:
            blueprint += f"\n### {agent}\n- Role:\n- Tools:\n- Dependencies:\n"
        return self.workspace.write_file(f"blueprints/{system_name.lower().replace(' ', '_')}_blueprint.md", blueprint)

    def _design_workflow(self, agent_name: str, steps: list):
        """Design a workflow for an agent."""
        workflow = f"# {agent_name} Workflow\n\n"
        for i, step in enumerate(steps, 1):
            workflow += f"## Step {i}: {step}\n- Input:\n- Process:\n- Output:\n- Tools:\n\n"
        return self.workspace.write_file(f"workflows/{agent_name.lower().replace(' ', '_')}_workflow.md", workflow)