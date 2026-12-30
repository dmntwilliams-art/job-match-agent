# Roadmap

Where this project is going. Nothing below is built yet unless it says so.

## Stage 1: Cybersecurity and AI governance (now)

Cybersecurity, AI governance, AI safety, trust and safety, and GRC roles in the U.S. The search, filters, and ranking have had a first test run.

## Stage 2: The whole IT field

Add settings for each field, so a person picks one and doesn't have to write search rules.

On December 29, 2026, I tested trial title searches against the 106 company feeds already in use. These are U.S. or remote jobs posted in the last 14 days, matched on title and location only. Some jobs count in more than one field.

| Field | Recent jobs found |
|---|---|
| Software engineering | 103 |
| Cybersecurity | 25 |
| Cloud, DevOps, and site reliability | 19 |
| Architecture | 18 |
| Data and AI | 14 |
| Help desk, systems, and networking | 6 |
| Penetration testing and red team | 2 |

That's 177 different jobs at 42 companies.

**What the test showed**

- Software engineering has enough jobs to start with.
- Penetration testing and IT support need more sources. These feeds lean toward tech companies, and much of that work is at consulting firms, service providers, and government contractors.
- Titles can mislead. Many "solutions architect" jobs are part of a sales team, so each field needs its own rules.

**What has to be built**

- [ ] A settings file for each field
- [ ] Rules for experience level and certifications
- [ ] Company feeds that cover consulting firms and IT service providers
- [ ] A test with real job seekers in at least two other IT fields
