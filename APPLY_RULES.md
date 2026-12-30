# Apply Rules

Which sites and systems may the agent apply on automatically? A site needs written permission in its own terms or documentation. Silence doesn't count as permission.

Last checked: 2026-12-29

| Site or system | Read jobs automatically? | Submit automatically? | Lane | Source |
|---|---|---|---|---|
| LinkedIn | No | No. Its User Agreement bans unauthorized bots | Manual only | [LinkedIn help](https://www.linkedin.com/help/linkedin/answer/a1341387) |
| Greenhouse job board API | Yes, no key needed | Only with an API key, which appears to be the employer's | READY | [Greenhouse docs](https://docs.greenhouse.io/job-board.html) |
| Ashby | Not checked at the source yet | No permission found. Employers can reject applications that look like bots | READY | [Ashby docs](https://docs.ashbyhq.com/job-board-application-spam-protection) |
| Open Job Context Protocol (OJCP) | Yes, with a few early providers | No live apply option listed | Watch | [Adopter list](https://github.com/ojcp-org/ojcp/blob/main/ADOPTERS.md) |

**Result so far:** no site is confirmed for the AUTO lane.

## How a site gets into AUTO

1. Its terms or documentation permit automated applications, or the employer gives permission in writing.
2. It has no human verification step.
3. The link to that rule and the date checked are recorded.

A site leaves AUTO if its rules change or a human check appears.
