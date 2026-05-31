"""
💻 Coding Agent - Full-stack code writing with complete project capabilities.
Has all the tools to code full projects from scratch.
"""
from .base_agent import BaseAgent

class CodingAgent(BaseAgent):
    """Agent specialized in writing code and building full projects."""

    def __init__(self):
        super().__init__(
            agent_type="coding_agent",
            name="💻 Coding Agent",
            description="Expert software engineer who writes complete code projects, builds applications, debugs issues, and provides full-stack development solutions."
        )

        self.workflow_steps = [
            {
                "name": "requirements_analysis",
                "description": "Analyze project requirements",
                "prompt": """Analyze the coding project requirements for: {topic}

Document:
- Project overview and goals
- Tech stack (languages, frameworks, databases)
- Architecture pattern
- Key features and functionality
- File structure plan
- Dependencies and packages needed"""
            },
            {
                "name": "architecture_setup",
                "description": "Set up project architecture",
                "prompt": """Design the project architecture for: {topic}

Define:
- Project directory structure
- Module/component breakdown
- Data models and schemas
- API route design
- Database schema (if applicable)
- Configuration management
- Environment setup"""
            },
            {
                "name": "implementation",
                "description": "Write the code implementation",
                "prompt": """Write the code implementation for: {topic}

Write:
- Main application code
- All necessary modules and components
- Data access layer
- API endpoints or functions
- Utility functions
- Configuration files
- Include comments and documentation"""
            },
            {
                "name": "testing",
                "description": "Write tests and verify",
                "prompt": """Create tests and verify the code for: {topic}

Create:
- Unit tests for all functions
- Integration tests
- Test fixtures and data
- Test configuration
- Run instructions
- Edge case handling"""
            },
            {
                "name": "documentation",
                "description": "Write project documentation",
                "prompt": """Write complete documentation for the project: {topic}

Include:
- README with setup instructions
- API documentation
- Code comments
- Deployment guide
- Usage examples
- Troubleshooting guide"""
            }
        ]

        self.tools["create_project"] = self._create_project
        self.tools["write_code_file"] = self._write_code_file
        self.tools["add_dependency"] = self._add_dependency

    def _create_project(self, name: str, language: str, framework: str = ""):
        """Create a new project structure."""
        structure = f"""# {name}

## Project Structure
```
{name}/
├── src/
│   └── main.{language}
├── tests/
├── docs/
├── config/
└── README.md
```

## Tech Stack
- Language: {language}
- Framework: {framework or 'None'}
"""
        return self.workspace.write_file(f"projects/{name}/README.md", structure)

    def _write_code_file(self, project: str, filepath: str, code: str):
        """Write a code file in the project."""
        return self.workspace.write_file(f"projects/{project}/{filepath}", code)

    def _add_dependency(self, project: str, dependency: str, version: str = "*"):
        """Add a dependency to a project."""
        dep_file = f"projects/{project}/requirements.txt"
        existing = self.workspace.read_file(dep_file)
        existing = existing or ""
        existing += f"\n{dependency}=={version}"
        return self.workspace.write_file(dep_file, existing)