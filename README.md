# AI Business Analysis Assistant

*A Python prototype exploring how generative AI can turn stakeholder meeting notes into structured, reviewable business analysis deliverables.*

## Why I built this

A lot of business analysis work starts with messy notes. People raise questions, suggest solutions, make decisions, and sometimes leave important details unresolved. Turning those discussions into clear requirements, user stories, and test cases takes time.

I built this project to explore how AI could help with the first draft **without taking decisions away from the analyst or stakeholders**. I used ChatGPT as a technical thought partner to help develop the code, refresh my knowledge, and explore different approaches. My focus was on understanding the workflow, questioning the results, and applying my business analysis experience to the design.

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

A payment-related discussion used to demonstrate the requirements-to-UAT workflow. The example includes a structured JSON analysis and four CSV exports.

- [Analysis JSON](examples/payments_confirmation/meeting_notes_analysis.json)
- [Requirements review](examples/payments_confirmation/requirements_review.csv)
- [Jira-style story drafts](examples/payments_confirmation/jira_story_drafts.csv)
- [UAT test drafts](examples/payments_confirmation/uat_test_drafts.csv)
- [Traceability matrix](examples/payments_confirmation/traceability_matrix.csv)

**Input notes:** [`samples/meeting_notes_payments_confirmation.txt`](samples/meeting_notes_payments_confirmation.txt)

### Example 2 — Case intake and routing

**[View saved outputs](examples/case_intake_and_routing/)**

A less polished stakeholder conversation with interruptions, competing requirements, and unresolved decisions. It helps test whether the application separates supported business needs from information requiring clarification.

- [Analysis JSON](examples/case_intake_and_routing/meeting_notes_v1_analysis.json)
- [Requirements review](examples/case_intake_and_routing/requirements_review.csv)
- [Jira-style story drafts](examples/case_intake_and_routing/jira_story_drafts.csv)
- [UAT test drafts](examples/case_intake_and_routing/uat_test_drafts.csv)
- [Traceability matrix](examples/case_intake_and_routing/traceability_matrix.csv)

**Input notes:** [`samples/meeting_notes_case_intake_routing.txt`](samples/meeting_notes_case_intake_routing.txt)

### Example 3 — Core banking conversion kickoff

**[View saved outputs](examples/core_banking_conversion/)**

A fictional credit union kickoff for a migration from Fiserv Spectrum to Fiserv DNA. The meeting spans eight business pillars: Member Services, Deposits, Lending, Payments & Cards, Digital Banking, Branch & Support, Finance, and Risk & Compliance. It tests how the application handles shared business rules, cross-team dependencies, financial controls, scope decisions, and unresolved migration questions.

The example folder contains the saved analysis JSON and its requirements, user story, UAT, and traceability CSV exports.

**Input notes:** [`samples/meeting_notes_core_banking_conversion_kickoff.txt`](samples/meeting_notes_core_banking_conversion_kickoff.txt)

### Example 4 — Core banking conversion with messy notes

**[View saved outputs](examples/core_banking_conversion_messy/)**

A second core-banking scenario written as informal working notes rather than a structured transcript. Shorthand, repeated points, contradictions, and missing details test how the application handles unstructured information without inventing answers. Source timestamps may correctly be reported as `not available`.

The example folder contains the saved analysis JSON and corresponding CSV exports.

**Input notes:** [`samples/meeting_notes_spectrum_to_dna_messy_working_notes.txt`](samples/meeting_notes_spectrum_to_dna_messy_working_notes.txt)

Both core-banking scenarios are **synthetic training examples**, not documentation from a real credit union conversion. In all four scenarios, the useful question isn't just whether the files were generated; it's whether the proposed requirements, classifications, and tests accurately reflect the source information.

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

This is a working V1.1 proof of concept, not a production requirements-management system. AI-generated content requires BSA review. Pydantic validates output structure and Python checks certain traceability relationships, but neither guarantees that all meaningful requirements have been extracted or interpreted correctly. The RISE prompt includes a completeness-review instruction, but it is part of the same AI request—not an independent verification step.

The application does not automatically verify every evidence quote, record stakeholder approvals, create Jira issues, or execute UAT. Open questions are retained in JSON rather than a separate tracking CSV.

A future version could separate requirements discovery from downstream artifact generation, run an independent coverage review, and compare findings with a BSA-reviewed reference inventory. For V1.0, I focused on a working and understandable prototype whose outputs can be inspected, questioned, and improved.
