"""Inspect meeting notes and perform AI-powered business analysis."""


from openai import OpenAI
from models import MeetingAnalysis

from prompts import BSA_INSTRUCTIONS


def inspect_notes(meeting_notes: str) -> dict[str, int]:
    """Returns basic transcript statistics without calling the AI model."""
    lines = meeting_notes.splitlines()

    # A leading "[" indicates a possible timestamp, not a validated timestamp.
    timestamp_count = 0
    for line in lines:
        if line.strip().startswith("["):
            timestamp_count += 1

    return {
        "total_lines": len(lines),
        "timestamped_entries": timestamp_count,
        "word_count": len(meeting_notes.split()),
        "character_count": len(meeting_notes),
    }


def extract_requirements(meeting_notes: str) -> MeetingAnalysis:
    """Request AI analysis and return the parsed MeetingAnalysis object."""
    client = OpenAI(max_retries=0, timeout=90.0)

    response = client.responses.parse(
        model="gpt-5.4-mini",
        input=[
            {"role": "system", "content": BSA_INSTRUCTIONS},
            {"role": "user", "content": meeting_notes},
        ],
        text_format=MeetingAnalysis,
        store=False,
    )

    if response.output_parsed is None:
        raise RuntimeError("No structured response returned.")

    return response.output_parsed
