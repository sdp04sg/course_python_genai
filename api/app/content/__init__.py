"""Tutorial content, interview questions and interview problems for app.curriculum."""

from app.content import (
    agents_mcp,
    backend,
    docker,
    dsa,
    fastapi_course,
    genai,
    integrations,
    interview_ai,
    interview_backend,
    interview_dsa,
    interview_frontend_devops,
    interview_integrations,
    interview_linux,
    interview_python,
    interview_react,
    interview_server_side,
    interview_system_design,
    linux,
    mongodb,
    postgres,
    problems_dsa,
    problems_integrations,
    problems_linux,
    problems_react,
    problems_system_design,
    python_advanced,
    python_foundations,
    react,
    system_design,
    typescript,
)

LESSON_CONTENT: dict[str, dict] = {}
for _course in (
    python_foundations,
    dsa,
    python_advanced,
    fastapi_course,
    backend,
    integrations,
    postgres,
    mongodb,
    typescript,
    react,
    linux,
    docker,
    system_design,
    genai,
    agents_mcp,
):
    LESSON_CONTENT.update(_course.CONTENT)

INTERVIEW_QUESTIONS: dict[str, list[dict]] = {}
for _group in (
    interview_python,
    interview_dsa,
    interview_backend,
    interview_server_side,
    interview_integrations,
    interview_frontend_devops,
    interview_react,
    interview_linux,
    interview_system_design,
    interview_ai,
):
    INTERVIEW_QUESTIONS.update(_group.INTERVIEW)

for _lesson_id, _content in LESSON_CONTENT.items():
    _content["interview"] = INTERVIEW_QUESTIONS.get(_lesson_id, [])
    _content["problems"] = []

# Interview problems (coding and design) for the courses that have them, keyed by course id.
COURSE_PROBLEMS: dict[str, list[dict]] = {
    "dsa": problems_dsa.PROBLEMS,
    "integrations": problems_integrations.PROBLEMS,
    "linux": problems_linux.PROBLEMS,
    "react": problems_react.PROBLEMS,
    "system-design": problems_system_design.PROBLEMS,
}

# Each lesson lists the problems that practise it, so a lesson page can link to them.
for _course_id, _problems in COURSE_PROBLEMS.items():
    for _problem in _problems:
        for _lesson_id in _problem["lessons"]:
            if _lesson_id not in LESSON_CONTENT:
                raise ValueError(f"Problem {_problem['id']} refers to unknown lesson {_lesson_id}")
            LESSON_CONTENT[_lesson_id]["problems"].append(
                {
                    "id": _problem["id"],
                    "title": _problem["title"],
                    "difficulty": _problem["difficulty"],
                    "course_id": _course_id,
                }
            )
