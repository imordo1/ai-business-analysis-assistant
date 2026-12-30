"""
AI Business Analysis Assistant
Author: Itai Mordo

Purpose:
    Transform unstructured stakeholder meeting notes into structured business analysis deliverables using generative AI.

Responsibilities:
    - Read and inspect meeting notes.
    - Coordinate AI-powered requirements extraction.
    - Export requirements for business review.
    - Generate draft Jira user stories and acceptance criteria.
    - Generate draft UAT test scenarios.
    - Build a Requirements Traceability Matrix (RTM).

Design Considerations:
    - Maintain human oversight of AI-generated deliverables.
    - Preserve traceability across downstream artifacts.
    - Identify missing requirement and test coverage.
    - Minimize unnecessary API calls.
    - Support Excel-compatible business review workflows.

Limitations:
    Generated artifacts require human validation.
    The application does not approve requirements, execute tests,  or submit issues directly to Jira.
"""

import argparse  # Read named options supplied at the CLI.
import csv  # Write CSV files using this standard library.
from pathlib import Path  # Allows filepath handling
from analyzer import extract_requirements, inspect_notes


def export_requirements_csv(analysis, output_dir):
    """Export AI-generated requirements with empty human-review fields."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_file = output_dir / "requirements_review.csv"

    # CSV column order. These names must match the dictionary keys we write.
    fieldnames = [
        "requirement_id",
        "title",
        "description",
        "status",
        "reported_by",
        "evidence_quote",
        "source_timestamp",
        "review_status",
        "review_comments",
    ]

    # "w" overwrites a file with the same name. newline="" avoids extra
    # blank lines, and utf-8-sig improves compatibility with Excel.
    with csv_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        # The AI-generated requirements are treated as drafts for a BSA review
        # The requirements must be validated for accuracy and completeness before approved for downstream use
        for requirement in analysis.requirements:
            row = requirement.model_dump()  # Pydantic object -> Python dict.
            row["review_status"] = "Pending Review"
            row["review_comments"] = ""
            writer.writerow(row)

    return csv_file


def export_stories_csv(analysis, output_dir):
    """Export draft user stories with readable lists and review fields."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_file = output_dir / "jira_story_drafts.csv"

    fieldnames = [
        "story_id",
        "linked_requirement_ids",
        "summary",
        "user_story",
        "acceptance_criteria",
        "priority",
        "review_status",
        "review_comments",
    ]

    with csv_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for story in analysis.user_stories:
            row = story.model_dump()

            # Lists are preserved in JSON but converted to text for CSV cells.
            row["acceptance_criteria"] = "\n".join(story.acceptance_criteria)
            row["linked_requirement_ids"] = ", ".join(
                story.linked_requirement_ids
            )
            row["review_status"] = "Pending Review"
            row["review_comments"] = ""
            writer.writerow(row)

    return csv_file


def export_uat_csv(analysis, output_dir):
    """Export draft UAT designs; do not imply tests were executed."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_file = output_dir / "uat_test_drafts.csv"

    fieldnames = [
        "test_id",
        "story_id",
        "linked_requirement_ids",
        "test_type",
        "title",
        "preconditions",
        "steps",
        "expected_result",
        "review_status",
        "review_comments",
    ]

    with csv_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for test in analysis.uat_test_cases:
            row = test.model_dump()
            row["linked_requirement_ids"] = ", ".join(
                test.linked_requirement_ids
            )

            # Number each step starting at 1; put each step on its own line.
            row["steps"] = "\n".join(
                f"{number}. {step}"
                for number, step in enumerate(test.steps, start=1)
            )
            row["review_status"] = "Pending Review"
            row["review_comments"] = ""
            writer.writerow(row)

    return csv_file


def export_traceability_csv(analysis, output_dir):
    """Export requirement-story-test links, including missing draft coverage.

    Validate IDs first so broken references do not appear as valid coverage.
    A linked test draft does not prove that the test is correct or executed.
    """
    requirements = analysis.requirements
    stories = analysis.user_stories
    tests = analysis.uat_test_cases

    # A set holds unique requirement IDs. A dictionary lets us look up a user story by its ID rather than searching the list each time.
    req_ids = {requirement.requirement_id for requirement in requirements}
    story_by_id = {story.story_id: story for story in stories}

    # Compare unique ID counts with record counts to identify duplicates.
    if len(req_ids) != len(requirements):
        raise ValueError("Duplicate requirement IDs found")
    if len(story_by_id) != len(stories):
        raise ValueError("Duplicate story IDs found")
    if len({test.test_id for test in tests}) != len(tests):
        raise ValueError("Duplicate test IDs found")

    # Every ID referenced by a story must exist in the requirement list.
    for story in stories:
        for req_id in story.linked_requirement_ids:
            if req_id not in req_ids:
                raise ValueError(f"{story.story_id} references missing {req_id}")

    # Each test must reference a real story and a requirement linked to it.
    for test in tests:
        story = story_by_id.get(test.story_id)
        if story is None:
            raise ValueError(
                f"{test.test_id} references missing story {test.story_id}"
            )
        for req_id in test.linked_requirement_ids:
            if req_id not in story.linked_requirement_ids:
                raise ValueError(
                    f"{test.test_id} has invalid requirement link {req_id}"
                )

    output_dir.mkdir(parents=True, exist_ok=True)
    csv_file = output_dir / "traceability_matrix.csv"
    fieldnames = ["requirement_id", "story_id", "test_id", "coverage_status"]

    with csv_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        # Use requirements as the starting point for traceability.
        # Retain requirements without linked stories to identify coverage gaps during backlog refinement and UAT planning.
        for requirement in requirements:
            req_id = requirement.requirement_id
            linked_stories = [
                story for story in stories
                if req_id in story.linked_requirement_ids
            ]

            if not linked_stories:
                writer.writerow({
                    "requirement_id": req_id,
                    "story_id": "",
                    "test_id": "",
                    "coverage_status": "No User Story",
                })
                continue  # Move to the next requirement.

            for story in linked_stories:
                # A user story may address multiple requirements, while a test case may validate only a subset.
                # Match both story and requirement IDs to avoid overstating test coverage in the traceability matrix.
                linked_tests = [
                    test for test in tests
                    if test.story_id == story.story_id
                    and req_id in test.linked_requirement_ids
                ]

                if not linked_tests:
                    writer.writerow({
                        "requirement_id": req_id,
                        "story_id": story.story_id,
                        "test_id": "",
                        "coverage_status": "No Test Draft",
                    })

                for test in linked_tests:
                    writer.writerow({
                        "requirement_id": req_id,
                        "story_id": story.story_id,
                        "test_id": test.test_id,
                        "coverage_status": "Test Draft Linked",
                    })

    return csv_file


def main():
    """Read meeting notes, optionally call AI, and save review-ready drafts."""
    print("AI Requirements Assistant")

    # 1. Accept a required input-file path and an optional --live flag.
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()

    # 2. Convert the path string into a Path object and check the file.
    input_file = Path(args.input)
    if not input_file.is_file():
        print(f"Error: File not found: {input_file}")
        return

    # 3. Read the meeting notes into a Python string.
    meeting_notes = input_file.read_text(encoding="utf-8")

    # 4. Inspect the notes locally; this function does NOT call the API.
    results = inspect_notes(meeting_notes)
    print("\n--- Input Analysis ---")
    for key, value in results.items():
        print(f"{key}: {value}")

    # For this learning prototype, print the input so it can be inspected.
    # Real meeting notes may be sensitive; use synthetic data in public demos.
    print("\n--- Meeting Notes For You---")
    print(meeting_notes)

    # 5. Only the --live glag initiates a paid OpenAI API request.
    if args.live:
        analysis = extract_requirements(meeting_notes)
        print("\n--- AI Requirements Analysis ---")
        print(analysis.model_dump_json(indent=2))

        # 6. Save the structured result for later review or re-export.
        output_folder = Path("outputs")
        output_folder.mkdir(parents=True, exist_ok=True)
        output_file = output_folder / f"{input_file.stem}_analysis.json"
        output_file.write_text(
            analysis.model_dump_json(indent=2),
            encoding="utf-8",
        )
        print(f"\nAnalysis saved to: {output_file}")

        # 7. Generate all downstream artifacts from the same structured analysis to maintain consistency across requirements, user stories, test cases and the traceability matrix.
        # This also avoids additional API calls/generation costs.
        requirements_file = export_requirements_csv(analysis, output_folder)
        print(f"Requirements CSV saved: {requirements_file}")

        stories_file = export_stories_csv(analysis, output_folder)
        print(f"Jira Story Drafts CSV saved: {stories_file}")

        uat_file = export_uat_csv(analysis, output_folder)
        print(f"UAT Test Cases CSV saved: {uat_file}")

        rtm_file = export_traceability_csv(analysis, output_folder)
        print(f"RTM CSV saved: {rtm_file}")
    else:
        print("\nPreview mode: no API call made.")


# This conditional starts main() only when app.py is executed directly.
if __name__ == "__main__":
    main()
