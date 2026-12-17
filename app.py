# AI Requirements Assistant
# Main application entry point

## argparse - Python's built-in module for handling command-line arguments
from analyzer import inspect_notes, extract_requirements
##from validator import validate_evidence
import argparse
from pathlib import Path


### Orchestration Layer. Takes the input file, validates, runs basic checks, and decides whether to call API to extract structured requirements
# this is function that will coordinate the application
def main():
    print("AI Requirements Assistant")

    # 1. Define the command-line arguments. 
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--from-json")

    # 2. Read the arguments provided by the user
    args = parser.parse_args()

    # 3. Locate the input file
    input_file = Path(args.input)

    # 4. Check that the file exists
    if not input_file.is_file():
        print(f"Error: File not found: {input_file}")
        return

    # 5. Read the meeting notes
    meeting_notes = input_file.read_text(encoding="utf-8")

    results = inspect_notes(meeting_notes)
    print("\n--- Input Analysis ---")

    for key, value in results.items():
        print(f"{key}: {value}")

    # 6. Display the contents. This prints the header, followed by printing out the meeting notes
    print("\n--- Meeting Notes For You---")
    print(meeting_notes)

    ## This if/else block devides whether to make an API call or not."--live" option in terminal
   
    # 7. Decide whether to call the OpenAI API (if --live option provided)
    if args.live:

        # Generate structured requirements with AI
        analysis = extract_requirements(meeting_notes)

        print("\n--- AI Requirements Analysis ---")
        print(analysis.model_dump_json(indent=2))


        # Save the AI analysis to a JSON file
        output_folder = Path("outputs")
        output_folder.mkdir(exist_ok=True)

        output_file = (
            output_folder / f"{input_file.stem}_analysis.json"
        )

        output_file.write_text(
            analysis.model_dump_json(indent=2),
            encoding="utf-8"
        )

        print(f"\nAnalysis saved to: {output_file}")


        # 8. Validate each AI-generated requirement
    #     print("\n--- Evidence Validation ---")

    #     for index, requirement in enumerate(
    #         analysis.requirements, start=1
    #     ):
    #         issues = validate_evidence(
    #             requirement.evidence_quote,
    #             requirement.source_timestamp,
    #             meeting_notes
    #         )

    #         if issues:
    #             print(f"{index}. REVIEW: {requirement.title}")

    #             for issue in issues:
    #                 print(f"   - {issue}")
    #         else:
    #             print(f"{index}. PASS: {requirement.title}")

    else:
        print("\nPreview mode: no API call made.")
        # print("Evidence validation skipped.")

if __name__ == "__main__":
    main()
