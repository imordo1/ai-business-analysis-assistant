# AI Business Analysis Assistant

*A Python prototype exploring how generative AI can turn stakeholder meeting notes into structured, reviewable business analysis deliverables.*

## Why I built this

Even when teams use AI to record transcripts or summarize meetings, business analysis still starts in the weeds—with unstructured discussions full of ideas, unanswered questions, and unresolved details. Bridging the gap from a rough recap to clear requirements, user stories, and test cases takes time.

I built this tool to see how generative AI can accelerate that first draft while keeping analysts and stakeholders in control of the actual decisions. Using ChatGPT as a technical thought partner to build the code and explore different implementations, I focused on shaping the end-to-end workflow, critically evaluating the AI's outputs, and grounding the design in practical business analysis experience.

## What it does

The application reads a plain-text (`.txt`) meeting transcript or set of notes. In live mode, it uses the OpenAI API to produce:

- **Candidate requirements** classified as `confirmed`, `proposed`, or `unclear`, with supporting quotes and source timestamps when available
- **Draft user stories** with acceptance criteria and requirement links
- **Draft UAT test cases** with steps, expected results, and links to the requirements they address
- **Open questions** for items needing clarification or stakeholder follow-up

The complete analysis is saved as JSON and exported to four CSV files for BSA review:

| Output file | Purpose |
| --- | --- |
| `requirements_review.csv` | Candidate requirements, source evidence, and analyst review fields |
| `jira_story_drafts.csv` | User stories, acceptance criteria, priorities, and requirement links |
| `uat_test_drafts.csv` | Draft test cases, steps, expected results, and direct requirement links |
| `traceability_matrix.csv` | Requirement-to-story-to-test links, including gaps in draft coverage |

These are **working drafts**, not approved requirements, Jira tickets, or executed UAT results. Open questions are included in the JSON analysis.

## Explore the examples

I included four fictional scenarios to demonstrate how the application handles different business discussions and styles of meeting notes. The examples contain saved AI-generated output for review, not stakeholder-approved documentation.

| Example | Input style | What it demonstrates |
| --- | --- | --- |
| [1. Payment confirmation](examples/payments_confirmation/) | Payment-related meeting notes | Requirements, stories, UAT, and traceability for a payment workflow |
| [2. Case intake and routing](examples/case_intake_and_routing/) | Less polished stakeholder discussion | Conflicting input, unclear decisions, and follow-up questions |
| [3. Core banking conversion](examples/core_banking_conversion/) | Timestamped program kickoff | Cross-functional requirements and dependencies across eight business pillars |
| [4. Core banking conversion — messy notes](examples/core_banking_conversion_messy/) | Informal notes without timestamps | Extracting reviewable drafts from fragments, shorthand, and ambiguity |

### Example 1 — Payment confirmation

**[View saved outputs](examples/payments_confirmation/)**

A payment-related discussion used to demonstrate the requirements-to-UAT workflow. The example includes a structured JSON analysis and four CSV exports:

- [Analysis JSON](examples/payments_confirmation/meeting_notes_analysis.json)
- [Requirements review](examples/payments_confirmation/requirements_review.csv)
- [Jira-style story drafts](examples/payments_confirmation/jira_story_drafts.csv)
- [UAT test drafts](examples/payments_confirmation/uat_test_drafts.csv)
- [Traceability matrix](examples/payments_confirmation/traceability_matrix.csv)

**Input notes:** [`samples/meeting_notes_payments_confirmation.txt`](samples/meeting_notes_payments_confirmation.txt)

### Example 2 — Case intake and routing

**[View saved outputs](examples/case_intake_and_routing/)**

An unpolished meeting transcript featuring cross-talk, conflicting requirements, and open decisions. Used to evaluate how well the tool distinguishes validated requirements from ambiguities requiring follow-up.

Includes the saved analysis JSON and corresponding CSV exports.

**Input notes:** [`samples/meeting_notes_case_intake_routing.txt`](samples/meeting_notes_case_intake_routing.txt)

### Example 3 — Core banking conversion kickoff

**[View saved outputs](examples/core_banking_conversion/)**

A realistic kickoff transcript for a credit union core migration (Fiserv Spectrum to Fiserv DNA) involving eight teams: Member Services, Deposits, Lending, Payments & Cards, Digital Banking, Branch & Support, Finance, and Risk & Compliance. Designed to test the app's ability to untangle cross-team dependencies, shared business rules, compliance controls, scope boundaries, and unresolved questions.

Includes the saved analysis JSON and corresponding CSV exports.

**Input notes:** [`samples/meeting_notes_core_banking_conversion_kickoff.txt`](samples/meeting_notes_core_banking_conversion_kickoff.txt)

### Example 4 — Core banking conversion with messy notes

**[View saved outputs](examples/core_banking_conversion_messy/)**

A companion core-banking dataset written as rough, informal working notes instead of a clean transcript. Including shorthand, duplicate points, contradictions, and gaps, this scenario tests how well the tool handles unstructured text without inventing details—correctly marking source timestamps as 'not available'.

Includes the saved analysis JSON and corresponding CSV exports.

**Input notes:** [`samples/meeting_notes_spectrum_to_dna_messy_working_notes.txt`](samples/meeting_notes_spectrum_to_dna_messy_working_notes.txt)

Note: All sample scenarios use fictional data—none of this comes from real client or credit union records.

## How it works

The application uses a RISE-based prompt (Role, Input, Steps, Expectations) to guide business analysis. It asks the model to work from source evidence, distinguish confirmed decisions from proposals, identify unanswered questions, and link requirements to user stories and test cases.

Pydantic defines the expected data structure. Python manages local input processing, JSON/CSV exports, and checks for missing or inconsistent requirement, story, and test references. The traceability matrix starts with every extracted requirement, allowing missing story or test links to remain visible.

The main files are:

- `app.py` — reads meeting notes, coordinates the workflow, and exports analysis results
- `analyzer.py` — inspects basic meeting statistics and requests AI analysis
- `models.py` — defines Pydantic data models
- `prompts.py` — contains the RISE instructions and business rules for the model
- `samples/` — fictional meeting notes used as sample inputs
- `examples/` —  JSON and CSV outputs of the model for demonstration
- `decisions.md` — key design decisions and trade-offs
- `requirements.txt` — Python dependencies

Newly generated files go into `outputs/`, which is excluded from Git. Saved demonstrations are kept separately in `examples/`.

## Run it locally

The project was developed with Python 3.13. From the project folder, install dependencies:

```powershell
py -3.13 -m pip install -r requirements.txt
```

Preview a sample and its basic statistics **without calling the API**:

```powershell
py -3.13 app.py --input samples/meeting_notes_payments_confirmation.txt
```

To generate an analysis, first configure the `OPENAI_API_KEY` environment variable locally, then run:

```powershell
py -3.13 app.py --input samples/meeting_notes_payments_confirmation.txt --live
```

To try a less structured input:

```powershell
py -3.13 app.py --input samples/meeting_notes_spectrum_to_dna_messy_working_notes.txt --live
```

Live mode makes an API request. The JSON and four CSV files are written to `outputs/`. The four CSV filenames are reused, so later runs can overwrite earlier exports.

## Current limitations and future improvements

This is a working v1.0 proof of concept, and all AI-generated outputs still require BSA review. While Pydantic validates the output schema and Python checks traceability links, neither guarantees that every requirement was captured or interpreted accurately. The RISE prompt includes a completeness-review step, but because it runs within the same AI call, it isn't an independent verification check.

Currently, the tool does not verify exact quote matches against the source text, track stakeholder sign-offs, push tickets to Jira, or execute UAT. Open questions are also stored only in the JSON output rather than exported to their own CSV.

Ideas for v2.0:
- Separate requirements discovery from downstream story and test generation
- Add an independent second-pass coverage check
- Benchmark outputs against a BSA-reviewed reference baseline

For v1.0, the goal was keeping the prototype transparent and easy to inspect so every output can be questioned and refined.
