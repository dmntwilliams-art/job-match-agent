# Roadmap

Where this project is going. Checked boxes are built. Open ones aren't.

## Stage 1: Cybersecurity and AI governance (now)

Cybersecurity, AI governance, AI safety, trust and safety, and GRC roles in the U.S. The search, filters, and ranking have had a first test run.

## Stage 2: The whole IT field

Each field has its own settings file, so a person picks one and doesn't have to write search rules. The seven files are built and tested on live jobs. See [fields/](fields/README.md) for the files and what each one found.

On December 29, 2026, they found 320 different recent jobs at 73 companies, anywhere in the U.S. or remote.

**What the test showed**

- Software engineering, cybersecurity, and data have enough jobs to be useful now.
- Penetration testing (4) and architecture (6) are still thin, even after adding 47 consulting firms, service providers, and government contractors.
- Penetration testing jobs stay open longer. Only 4 of 53 matches were posted in the last 14 days.
- Titles can mislead. "SOC" can mean a security operations center or a computer chip, so each field needs its own rules.

**What has to be built**

- [x] A settings file for each field
- [x] Compare each job with a person's skills, years, and clearance in the browser demo
- [ ] The same comparison in the main scoring script
- [x] First 47 feeds from consulting firms, IT service providers, and government contractors
- [x] Support for Workable and SmartRecruiters
- [x] A demo anyone can run in a browser
- [ ] Other ways to reach firms whose hiring systems don't have a public job feed
- [ ] A test with real job seekers in at least two other IT fields
