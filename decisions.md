# Build Notes & Next Ideas

*AI Business Analysis Assistant — v1.0*

A few decisions and observations I wanted to capture from building this project. I used ChatGPT to help write code, refresh technical concepts, and explore different approaches, while keeping my focus on applying BSA experience to the design, reviewing what the tool produced, and questioning anything that didn't look right.

## What I decided

**Start with a familiar problem.** Turning meeting notes into requirements, user stories, and UAT material takes time. I wanted to see if AI could speed up the first draft without replacing the analyst's judgment.

**Keep the first version manageable.** I built a Python CLI tool rather than starting with a web app or heavier architecture, and separated the Pydantic models into models.py to keep the codebase clean and easy to maintain.

**Treat everything as a draft.** I kept `confirmed`, `proposed`, and `unclear` classifications alongside supporting quotes and open questions. The goal is to help a BSA review a meeting—not to invent decisions or imply stakeholder approval.

**Make the outputs useful.** JSON was a good starting point, but I wanted files an analyst could actually work in. I added CSV exports with review fields for requirements, Jira-style stories, UAT drafts, and a traceability matrix.

**Make traceability show real coverage.** While reviewing early UAT outputs, I noticed tests linked to user stories without identifying the specific requirement being tested. I added direct requirement links and designed the matrix to surface requirements with missing story or test drafts. A populated link isn't the same thing as meaningful test coverage.

**Test beyond the clean example.** I ran the tool against messy working notes and a multi-team core-banking conversion kickoff. Repeating runs on the same notes also showed that the model could miss or merge requirements differently across passes. RISE instructions and Pydantic keep the structure consistent, but they don't guarantee complete or accurate business interpretation.

**Stop at a working V1.0.** I chose to publish a small, reviewable prototype rather than endlessly adding features. It proves out the workflow without pretending to be a production requirements-management system.

## Ideas for a future version

- Separate initial requirements discovery from downstream story and UAT generation, then run a check for missed requirements.
- Benchmark outputs against a BSA-reviewed reference set to measure completeness and consistency.
- Automatically validate source quotes against the transcript and flag questionable classifications.
- Export open questions to their own review tracker and preserve prior runs so analyst comments aren't overwritten.
- Add Jira integration—only after an explicit human review and approval step.

*Core boundary: AI prepares the drafts; the BSA validates the business meaning.*
