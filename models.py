"""
AI Business Analysis Assistant — Data Models

Purpose:
    Define the structured data contract for AI-generated business analysis deliverables using Pydantic.

Design considerations:
    - Standardize requirements, user stories and UAT test cases.
    - Preserve source evidence for stakeholder validation.
    - Support end-to-end requirements traceability.
    - Restrict classification values to predefined options.
    - Capture unresolved questions for further discovery.

Pydantic validates data structure and field constraints.
Business accuracy and referential integrity require validation and human review.
"""

from pydantic import BaseModel
from typing import Literal


class Requirement(BaseModel):
    """Capture a business requirement with supporting source evidence to facilitate stakeholder review and validation."""


    requirement_id: str
    title: str
    description: str
    # Distinguish confirmed requirements from proposals and ambiguous statements requiring further clarification.
    # Classification does not signify formal business approval.
    status: Literal["confirmed", "proposed", "unclear"]
    reported_by: str
    # Preserve the original meeting context so analysts can verify requirements against stakeholder statements.
    evidence_quote: str
    source_timestamp: str


class UserStory(BaseModel):
    """Translate requirements into Jira-ready user story drafts with acceptance criteria and requirement traceability.."""

    story_id: str
    summary: str
    user_story: str
    acceptance_criteria: list[str]
    # Allow unassigned priorities when business stakeholders have not established implementation priority.
    priority: Literal["High", "Medium", "Low", "Unassigned"]
    # Support stories that address multiple business requirements while maintaining upstream traceability.
    linked_requirement_ids: list[str]


class UATTestCase(BaseModel):
    """ Define draft UAT scenarios to support validation of user stories and their associated requirements."""

    test_id: str
    story_id: str
    # Identify the requirements covered by each test.
    linked_requirement_ids: list[str]
    test_type: Literal["positive", "negative", "boundary"]
    title: str
    preconditions: str
    steps: list[str]
    expected_result: str


class MeetingAnalysis(BaseModel):
    """Consolidate the AI-generated deliverables into a single response for downstream validation, review and export."""

    meeting_title: str
    requirements: list[Requirement]
    user_stories: list[UserStory]
    uat_test_cases: list[UATTestCase]
    open_questions: list[str]
