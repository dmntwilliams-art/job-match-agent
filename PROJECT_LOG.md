# Project Log

## 2026-12-29: Design and first test run

**Goal:** Cut the time spent finding and sorting AI safeguards, AI governance, and AI security roles.

**Decisions**

- Dropped auto-apply on every platform. It conflicts with some platforms' rules.
- Added three lanes: AUTO, READY, and SKIP. Unknown site rules default to READY.
- Set human verification as a stop. The agent logs the job and moves on, with no retries.
- Made clearance, engineering roles, location, and minimum pay hard rules.
- Kept personal data in a folder that Git ignores.

**Test run**

- Ran 13 job board searches, plus web searches for company and staffing agency postings.
- Picked 11 postings by hand from the results and scored them.
- 9 passed the hard rules. 2 were dropped for clearance level.
- Lane check: all 9 landed in READY, because no site has been confirmed to permit automation.

**What went wrong**

- Searches for remote AI governance and AI safeguards roles on the job board returned mostly unrelated jobs. The strongest match came from a staffing agency posting found through web search.
- Some listing pages were saved copies, days or weeks old, so they couldn't confirm a job was still open.
- One employer page couldn't be read, so that job was rated from other listings.

**Next**

- Check each top match on the employer's own site.
- Record whether I agree with each score, then adjust the weights.
- Read each site's terms and record whether automation is permitted.
- Build step 5, resume tailoring.
