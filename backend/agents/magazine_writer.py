"""
📰 Magazine Writer Agent - Creates magazines with articles and issues.
Workflow: Plan Issue → Research Topics → Write Articles → Layout → Publish
"""
from .base_agent import BaseAgent

class MagazineWriterAgent(BaseAgent):
    """Agent specialized in creating magazines."""

    def __init__(self):
        super().__init__(
            agent_type="magazine_writer",
            name="📰 Magazine Writer",
            description="Creative magazine writer who produces engaging magazines with themed issues, feature articles, columns, and editorial content."
        )

        self.workflow_steps = [
            {
                "name": "issue_planning",
                "description": "Plan the magazine issue",
                "prompt": """Plan a magazine issue about: {topic}

Define:
- Magazine name and theme
- Issue title and focus
- Target readership
- Feature articles (3-5)
- Regular columns
- Departments/sections
- Page count per section"""
            },
            {
                "name": "topic_research",
                "description": "Research articles topics",
                "prompt": """Research topics for the magazine issue about: {topic}

For each article:
- Interview sources and expert quotes
- Current trends and statistics
- Background information
- Visual content ideas (photos, infographics)
- Sidebar and pull-quote material"""
            },
            {
                "name": "write_articles",
                "description": "Write feature articles",
                "prompt": """Write feature articles for the magazine about: {topic}

Each article should have:
- Catchy headline and subheading
- Engaging lede (opening paragraph)
- Well-researched body content
- Expert quotes and statistics
- Compelling conclusion
- Author byline"""
            },
            {
                "name": "columns_departments",
                "description": "Write columns and departments",
                "prompt": """Write regular columns and departments for the magazine about: {topic}

Include:
- Editor's letter
- Opinion/editorial piece
- Industry news roundup
- Tips and advice column
- Product/service reviews
- Letters to the editor section"""
            },
            {
                "name": "final_layout",
                "description": "Format the complete magazine",
                "prompt": """Create the final magazine layout for: {topic}

Format as:
- Cover story and table of contents
- All feature articles with headings
- Columns and departments
- Image placement notes
- Sidebars and callout boxes
- Next issue preview

Use magazine-style markdown formatting."""
            }
        ]

        self.tools["create_issue"] = self._create_issue
        self.tools["write_article"] = self._write_article

    def _create_issue(self, magazine_name: str, issue_num: int, title: str):
        """Create a new issue structure."""
        content = f"# {magazine_name} - Issue #{issue_num}: {title}\n\n## Table of Contents\n\n## Feature Articles\n\n## Columns\n\n## Departments\n"
        return self.workspace.write_file(f"issues/issue_{issue_num:03d}_{title.lower().replace(' ', '_')}.md", content)

    def _write_article(self, issue_num: int, article_title: str, content: str):
        """Save an article to an issue."""
        filename = f"issue_{issue_num:03d}_{article_title.lower().replace(' ', '_')}.md"
        return self.workspace.write_file(f"issues/articles/{filename}", content)