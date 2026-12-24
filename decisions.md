# Build Notes & Next Ideas

*AI Business Analysis Assistant — V1.0

A few decisions and observations I wanted to keep from building this project. I used ChatGPT to help with code, refresh technical concepts, and explore different approaches. My focus was on applying my BSA experience to the design, reviewing what the application produced, and questioning what didn't look right.

## What I decided

**Start with a familiar problem.** Turning meeting notes into requirements, user stories, and UAT material takes time. I wanted to see whether AI could help with the first draft without replacing the analyst's judgment.

**Keep the first version manageable.** I chose a Python command-line tool instead of starting with a web app or a larger architecture. I also moved the Pydantic models into `models.py` so the code was easier to follow and maintain.

**Treat everything as a draft.** I kept `confirmed`, `proposed`, and `unclear` classifications, supporting quotes, and open questions. The point is to help a BSA review the meeting—not to invent decisions or imply stakeholder approval.

**Make the outputs useful.** JSON was a good starting point, but I wanted files an analyst could actually work with. I added CSV exports for requirements, Jira-style stories, UAT drafts, and a traceability matrix, with review fields where appropriate.

**Make traceability show real coverage.** While reviewing the first UAT outputs, I noticed that a test linked to a story but didn't identify the specific requirement it tested. I added direct requirement links and made the matrix show requirements with no story or test draft. A populated link is not the same thing as meaningful test coverage.

**Test beyond the clean example.** I tried different synthetic meetings, including messy notes and a core-banking conversion kickoff. Repeating the same analysis also showed that the model could miss or combine requirements differently. RISE instructions and Pydantic help keep the format consistent, but they don't guarantee a complete or correct business interpretation.

**Stop at a working V1.0.** I decided to publish a small, reviewable prototype rather than keep adding features. It demonstrates the workflow, but it isn't a production requirements-management system.

## Ideas for a future version

- Separate initial requirements extraction from story and UAT generation, then check for missed requirements.
- Compare outputs against a BSA-reviewed reference set to measure completeness and consistency.
- Validate source quotes automatically and flag questionable classifications.
- Give open questions their own review tracker and preserve prior runs so comments aren't overwritten.
- Consider Jira integration only after a clear human review and approval step.

Important to keep boundaries: AI prepares the drafts; the BSA validates the business meaning.
