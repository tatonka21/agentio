"""
🎓 eCourse Builder Agent - Builds online courses with modules and lessons.
Workflow: Design → Outline → Create Content → Build Assessments → Publish
"""
from .base_agent import BaseAgent

class EcourseBuilderAgent(BaseAgent):
    """Agent specialized in building online courses."""

    def __init__(self):
        super().__init__(
            agent_type="ecourse_builder",
            name="🎓 eCourse Builder",
            description="Expert course designer who builds comprehensive online courses with modules, lessons, assessments, and learning objectives."
        )

        self.workflow_steps = [
            {
                "name": "course_design",
                "description": "Design the course structure and learning objectives",
                "prompt": """Design a comprehensive online course about: {topic}

Define:
- Course title and description
- Target audience and prerequisites
- Learning objectives (what students will learn)
- Course duration and pace
- Module breakdown with estimated time per module
- Assessment strategy"""
            },
            {
                "name": "module_outline",
                "description": "Create detailed module outlines",
                "prompt": """Create detailed module outlines for the course about: {topic}

For each module include:
- Module title and learning objectives
- Lesson breakdown with topics covered
- Key concepts and terminology
- Practical exercises or assignments
- Resources and further reading"""
            },
            {
                "name": "lesson_content",
                "description": "Write lesson content",
                "prompt": """Write detailed lesson content for the course about: {topic}

For each lesson include:
- Engaging introduction
- Core content with examples
- Visual aids description (diagrams, charts)
- Key takeaways
- Practice exercises
- Summary and preview of next lesson"""
            },
            {
                "name": "assessments",
                "description": "Create assessments and quizzes",
                "prompt": """Create assessments for the course about: {topic}

Include:
- Module quizzes (5-10 questions each)
- Final course assessment
- Project-based assignments
- Answer keys and grading rubrics
- Self-assessment checklists"""
            },
            {
                "name": "publish",
                "description": "Format and export the course",
                "prompt": """Prepare the final course export for: {topic}

Format as:
- Course overview and syllabus
- All modules with lessons
- Assessments with answer keys
- Instructor guide
- Student resources and references

Use clear markdown formatting."""
            }
        ]

        self.tools["create_module"] = self._create_module
        self.tools["add_lesson"] = self._add_lesson

    def _create_module(self, course_name: str, module_num: int, title: str):
        """Create a module structure."""
        content = f"# Module {module_num}: {title}\n\n## Learning Objectives\n\n## Lessons\n\n## Quiz\n"
        return self.workspace.write_file(f"modules/module_{module_num:02d}_{title.lower().replace(' ', '_')}.md", content)

    def _add_lesson(self, module_num: int, lesson_num: int, title: str, content: str):
        """Add a lesson to a module."""
        filename = f"module_{module_num:02d}_lesson_{lesson_num:02d}_{title.lower().replace(' ', '_')}.md"
        return self.workspace.write_file(f"modules/{filename}", content)