"""Curriculum engine — structured Kabbalah lessons with progress tracking."""

from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
PROGRESS_FILE = Path.home() / ".sefirot" / "progress.json"


def _load_lessons() -> list[dict]:
    with open(DATA_DIR / "lessons.json", "r") as f:
        return json.load(f)


def get_progress() -> dict:
    """Load progress from ~/.sefirot/progress.json."""
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    return {"current_lesson": 1, "completed": [], "started": []}


def save_progress(progress: dict) -> None:
    """Save progress to disk."""
    PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f, indent=2)


def get_next_lesson() -> dict | None:
    """Get the next lesson the user should study."""
    lessons = _load_lessons()
    progress = get_progress()
    current = progress.get("current_lesson", 1)

    for lesson in lessons:
        if lesson["id"] == current:
            return lesson

    # If current is beyond range, they've completed the curriculum
    return None


def get_lesson_by_id(lesson_id: int) -> dict | None:
    """Get a specific lesson by its ID."""
    lessons = _load_lessons()
    for lesson in lessons:
        if lesson["id"] == lesson_id:
            return lesson
    return None


def complete_lesson(lesson_id: int) -> dict:
    """Mark a lesson as completed and advance progress."""
    progress = get_progress()
    if lesson_id not in progress["completed"]:
        progress["completed"].append(lesson_id)
    if lesson_id not in progress["started"]:
        progress["started"].append(lesson_id)

    # Advance to next lesson
    lessons = _load_lessons()
    for lesson in lessons:
        if lesson["id"] == lesson_id + 1:
            progress["current_lesson"] = lesson["id"]
            break

    save_progress(progress)
    return progress


def start_lesson(lesson_id: int) -> dict:
    """Mark a lesson as started."""
    progress = get_progress()
    if lesson_id not in progress["started"]:
        progress["started"].append(lesson_id)
    progress["current_lesson"] = lesson_id
    save_progress(progress)
    return progress


def reset_progress() -> dict:
    """Reset all progress."""
    progress = {"current_lesson": 1, "completed": [], "started": []}
    save_progress(progress)
    return progress


def render_lesson(lesson: dict, show_all: bool = False) -> str:
    """Render a lesson as formatted text.

    If show_all is False, show teaching + connection only (practice and reflection
    are for the user to engage with after reading).
    If show_all is True, show all sections.
    """
    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  LESSON {lesson['id']}: {lesson['title'].upper()}")
    lines.append(f"  {lesson.get('subtitle', '')}")
    lines.append(f"{'═' * 60}")
    lines.append(f"")

    # Prerequisites
    prereqs = lesson.get("prerequisites", [])
    if prereqs:
        lines.append(f"  Prerequisites: Lesson{'s' if len(prereqs) > 1 else ''} {', '.join(str(p) for p in prereqs)}")
        lines.append(f"")

    sections = lesson.get("sections", {})

    # Teaching
    teaching = sections.get("teaching", "")
    if teaching:
        lines.append(f"  ┌─ TEACHING")
        lines.append(f"  │")
        for para in teaching.split("\n"):
            if para.strip():
                lines.append(f"  │ {para.strip()}")
        lines.append(f"  └─")
        lines.append(f"")

    # Connection
    connection = sections.get("connection", "")
    if connection:
        lines.append(f"  ┌─ CONNECTION (How this builds on what you've learned)")
        lines.append(f"  │")
        for para in connection.split("\n"):
            if para.strip():
                lines.append(f"  │ {para.strip()}")
        lines.append(f"  └─")
        lines.append(f"")

    if not show_all:
        lines.append(f"  ── Practice and reflection sections available. ──")
        lines.append(f"  Use 'sefirot study --full' to see all sections,")
        lines.append(f"  or 'sefirot study --practice' to see exercises.")
        lines.append(f"")
        return "\n".join(lines)

    # Practice
    practice = sections.get("practice", "")
    if practice:
        lines.append(f"  ┌─ PRACTICE (Do this)")
        lines.append(f"  │")
        for para in practice.split("\n"):
            if para.strip():
                lines.append(f"  │ {para.strip()}")
        lines.append(f"  └─")
        lines.append(f"")

    # Reflection
    reflection = sections.get("reflection", "")
    if reflection:
        lines.append(f"  ┌─ REFLECTION (Sit with these)")
        lines.append(f"  │")
        for para in reflection.split("\n"):
            if para.strip():
                lines.append(f"  │ {para.strip()}")
        lines.append(f"  └─")
        lines.append(f"")

    # Key terms
    key_terms = lesson.get("key_terms", [])
    if key_terms:
        lines.append(f"  Key Terms:")
        for term in key_terms:
            lines.append(f"    • {term}")
        lines.append(f"")

    return "\n".join(lines)


def render_curriculum_overview() -> str:
    """Render an overview of the full curriculum with progress."""
    lessons = _load_lessons()
    progress = get_progress()
    completed = set(progress.get("completed", []))

    lines = []
    lines.append(f"{'═' * 60}")
    lines.append(f"  THE CURRICULUM — From Malkuth to Ein Sof")
    lines.append(f"  {len(completed)} of {len(lessons)} lessons completed")
    lines.append(f"{'═' * 60}")
    lines.append(f"")

    for lesson in lessons:
        lid = lesson["id"]
        status = "✓" if lid in completed else ("→" if lid == progress.get("current_lesson") else " ")
        lines.append(f"  {status} Lesson {lid:2d}: {lesson['title']}")
        if lesson.get("subtitle"):
            lines.append(f"              {lesson['subtitle']}")

    lines.append(f"")
    lines.append(f"  Current: Lesson {progress.get('current_lesson', 1)}")
    lines.append(f"  Use 'sefirot study' to continue")
    lines.append(f"  Use 'sefirot study --lesson N' to jump to a lesson")

    return "\n".join(lines)
