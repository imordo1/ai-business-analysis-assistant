"""
AI Business Analysis Assistant — Analysis Module

Purpose:
    Inspect meeting transcripts and extract structured business analysis deliverables using the OpenAI API.

Design considerations:
    - Support local transcript inspection before AI processing.
    - Separate business analysis instructions from application logic.
    - Enforce a consistent output structure using Pydantic.
    - Maintain human oversight of AI-generated requirements.
"""

from openai import OpenAI
from models import MeetingAnalysis

from prompts import BSA_INSTRUCTIONS


def inspect_notes(meeting_notes: str) -> dict[str, int]:
    """Generate basic transcript statistics for review w/o submitting meeting content to the API"""
    lines = meeting_notes.splitlines()

    # Identify potential timestamped entries to help assess transcript formatting and source traceability.
    # This check does not validate timestamp accuracy.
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
    """
    Submit meeting notes for structured AI analysis and return a MeetingAnalysis object for downstream validation and export.
    """

    # Disable automatic retries to control API usage. Apply a timeout to limit request duration.
    client = OpenAI(max_retries=0, timeout=90.0)

    # Keep business analysis instructions separate from meeting content so extraction rules can evolve independently of the API integration and application workflow.
    response = client.responses.parse(
        model="gpt-5.4-mini",
        input=[
            {"role": "system", "content": BSA_INSTRUCTIONS},
            {"role": "user", "content": meeting_notes},
        ],

        # Enforce the expected output structure through Pydantic to support consistent downstream processing.
        # Structural validation still requires human review and does not guarantee business accuracy.
        text_format=MeetingAnalysis,

        # Disable response storage for later API retrieval.
        store=False,
    )

    # Prevent downstream processing when a structured analysis is unavailable, avoiding incomplete or misleading exports.
    if response.output_parsed is None:
        raise RuntimeError("No structured response returned.")

    return response.output_parsed
