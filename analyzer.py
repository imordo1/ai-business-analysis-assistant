## analyzer.py
## Performs meeting notes analysis
from typing import Literal
from openai import OpenAI
from pydantic import BaseModel
from prompts import BSA_INSTRUCTIONS

def inspect_notes(meeting_notes):
    lines = meeting_notes.splitlines()

    timestamp_count = sum(
        1 for line in lines
        if line.strip().startswith("[")
    )

    return {
        "total_lines": len(lines),
        "timestamped_entries": timestamp_count,
        "character_count": len(meeting_notes)
    }


# Defines the structure of a single requirement
class Requirement(BaseModel):
    title: str
    description: str
    status: Literal["confirmed", "proposed", "unclear"]
    evidence_quote: str
    source_timestamp: str


# Defines the complete AI response
class MeetingAnalysis(BaseModel):
    meeting_title: str
    requirements: list[Requirement]
    open_questions: list[str]


# This function sends the data to the model (meeting notes)
def extract_requirements(meeting_notes):
    client = OpenAI(max_retries=0, timeout=90.0)
###
    response = client.responses.parse(
        model="gpt-5.4-mini",
        input=[
            {
                "role": "system",
                "content": BSA_INSTRUCTIONS
            },
            {
                "role": "user",
                "content": meeting_notes
            }
        ],
        text_format=MeetingAnalysis,
        store=False
    )

    if response.output_parsed is None:
        raise RuntimeError("No structured response returned.")

    return response.output_parsed

