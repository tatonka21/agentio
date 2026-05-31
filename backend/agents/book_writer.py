"""
📚 Book Writer Agent - Writes full textbooks and books with chapters.
Workflow: Outline → Research → Write Chapters → Review → Export
"""
from .base_agent import BaseAgent

class BookWriterAgent(BaseAgent):
    """Agent specialized in writing books and textbooks."""

    def __init__(self):
        super().__init__(
            agent_type="book_writer",
            name="📚 Book Writer",
            description="Expert book writer who creates comprehensive textbooks and books with well-structured chapters, thorough research, and professional formatting."
        )

        # Book-specific workflow
        self.workflow_steps = [
            {
                "name": "outline",
                "description": "Create a detailed book outline",
                "prompt": """Create a detailed book outline for a book about: {topic}

Include:
- Title and subtitle
- Target audience
- Table of contents with chapter summaries
- Key themes and concepts per chapter
- Estimated page count per chapter

Format as a structured outline."""
            },
            {
                "name": "research",
                "description": "Research the topic thoroughly",
                "prompt": """Research the following topic for a book: {topic}

Search for:
- Key concepts and definitions
- Recent developments and findings
- Expert opinions and sources
- Real-world examples and case studies
- Statistics and data points

Compile your research findings."""
            },
            {
                "name": "chapter_draft",
                "description": "Write the first chapter",
                "prompt": """Write the first chapter of a book about: {topic}

Based on the outline you created, write:
- An engaging introduction that hooks the reader
- Clear explanations of core concepts
- Examples and illustrations
- A smooth transition to the next chapter"""
            },
            {
                "name": "review",
                "description": "Review and polish the content",
                "prompt": """Review the book content written for: {topic}

Check for:
- Clarity and readability
- Factual accuracy
- Consistent tone and style
- Proper structure and flow
- Missing information"""
            },
            {
                "name": "export",
                "description": "Export the final book",
                "prompt": """Create a final export-ready version of the book about: {topic}

Format it as:
- Complete title page
- Table of contents
- All chapters with proper headings
- References and further reading
- About the author section

Use markdown formatting."""
            }
        ]

        # Add book-specific tools
        self.tools["generate_outline"] = self._generate_outline
        self.tools["write_chapter"] = self._write_chapter

    def _generate_outline(self, title: str, chapters: int = 10):
        """Generate a book outline structure."""
        outline = f"# {title}\n\n## Table of Contents\n\n"
        for i in range(1, chapters + 1):
            outline += f"### Chapter {i}: [Chapter Title]\n\n"
            outline += f"#### Key Topics:\n- Topic 1\n- Topic 2\n- Topic 3\n\n"
        return self.workspace.write_file("outline.md", outline)

    def _write_chapter(self, chapter_num: int, title: str, content: str):
        """Save a chapter to the workspace."""
        filename = f"chapter_{chapter_num:02d}_{title.lower().replace(' ', '_')}.md"
        return self.workspace.write_file(f"chapters/{filename}", content)

    async def write_book(self, title: str, num_chapters: int = 10) -> dict:
        """Convenience method to write a complete book."""
        self._generate_outline(title, num_chapters)
        result = await self.run_workflow(title)
        return result