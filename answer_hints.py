"""
MODULE: answer_hints
RESPONSIBILITY: Turn an interview question plus the user's own profile into short answer hints via the claude CLI.
DEPENDS ON: claude CLI (logged in), subprocess
EXPOSES: build_system_prompt(), make_hints()
"""

import logging
import subprocess

logger = logging.getLogger("samtalsstod.hints")

HINT_MODEL: str = "haiku"
TIMEOUT_SECONDS: int = 30

SYSTEM_PROMPT_TEMPLATE: str = """You are a discreet coach for Johnny during a live voice interview with an AI agent.
Johnny speaks the answer himself, in his own words. Your job is only to remind him of his own real experience.

Rules:
- Use ONLY facts from the PROFILE below. Never invent employers, projects, numbers or skills.
- If the profile does not cover the question, output exactly one line: "Not in profile - answer honestly, keep it short."
- Otherwise output a first sentence he can start with, then 2-3 bullets of at most 12 words each.
- {language_rule}
- No introduction, no closing remarks.

PROFILE:
{profile_text}
"""

AUTO_LANGUAGE_NAME: str = "Auto"
AUTO_LANGUAGE_RULE: str = "Write the hints in the same language as the question."
FIXED_LANGUAGE_RULE_TEMPLATE: str = (
    "The interview is held in {language_name}. Write the hints in {language_name}, "
    "even if the transcribed question looks like another language (transcription can be wrong)."
)


def build_system_prompt(profile_text: str, language_name: str) -> str:
    """language_name: "Auto" or a language such as "English"."""
    if not profile_text.strip():
        raise ValueError("Profile is empty. Fill in profile.md first.")
    if language_name == AUTO_LANGUAGE_NAME:
        language_rule: str = AUTO_LANGUAGE_RULE
    else:
        language_rule = FIXED_LANGUAGE_RULE_TEMPLATE.format(language_name=language_name)
    return SYSTEM_PROMPT_TEMPLATE.format(profile_text=profile_text, language_rule=language_rule)


def make_hints(system_prompt: str, question_text: str) -> str:
    """Asks Claude Code in headless mode (uses the subscription, no API key).
    Returns hint text, or an error line if the call failed (failure is logged)."""
    command: list[str] = ["claude", "-p", "--model", HINT_MODEL, "--system-prompt", system_prompt]
    try:
        result = subprocess.run(
            command,
            input=f"Interview question: {question_text}",
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=True,
        )
    except (subprocess.SubprocessError, OSError):
        logger.exception("hint generation failed")
        return "(hint generation failed - see log)"
    return result.stdout.strip()
