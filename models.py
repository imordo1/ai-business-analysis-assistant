"""Define Pydantic models for structured business analysis data."""

from pydantic import BaseModel
from typing import Literal


class Requirement(BaseModel):
    """Requirement draft including meeting source evidence and classification."""

    requirement_id: str
    title: str
    description: str
    status: Literal["confirmed", "proposed", "unclear"]
    reported_by: str
    evidence_quote: str
    source_timestamp: str


class UserStory(BaseModel):
    """User story draft with acceptance criteria and requirement links."""

    story_id: str
    summary: str
    user_story: str
    acceptance_criteria: list[str]
    priority: Literal["High", "Medium", "Low", "Unassigned"]
    linked_requirement_ids: list[str]


class UATTestCase(BaseModel):
    """UAT test case draft, linked to a user story and its requirements."""

    test_id: str
    story_id: str
    linked_requirement_ids: list[str]
    test_type: Literal["positive", "negative", "boundary"]
    title: str
    preconditions: str
    steps: list[str]
    expected_result: str


class MeetingAnalysis(BaseModel):
    """Complete structured analysis of one set of meeting notes."""

    meeting_title: str
    requirements: list[Requirement]
    user_stories: list[UserStory]
    uat_test_cases: list[UATTestCase]
    open_questions: list[str]
