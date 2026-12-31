# Roadmap

Where this project is going. Checked boxes are built. Open ones aren't.

## Stage 1: Cybersecurity and AI governance (now)

Cybersecurity, AI governance, AI safety, trust and safety, and GRC roles in the U.S. The search, filters, and ranking have had a first test run.

## Stage 2: The whole IT field

Each field has its own settings file, so a person picks one and doesn't have to write search rules. The seven files are built and tested on live jobs. See [fields/](fields/README.md) for the files and what each one found.

See the [field counts](fields/README.md) for the latest test.

**What the test showed**

- Software engineering, cybersecurity, and data have enough jobs to be useful now.
- Penetration testing and architecture are still thin, with fewer than 10 recent jobs each.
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

## Stage 3: Beyond IT (started)

- [x] Sales, marketing, finance, and HR, each with its own title rules and skills list
- [x] 240 more employers, for 480 in total
- [x] Boxes that search as you type and fix small typos
- [ ] More hiring systems that publish job feeds: Recruitee, Personio, Pinpoint, Gem, Polymer, and Teamtailor
- [ ] Feedback from people who work in each one
- [x] 1,000 employers
- [x] More than one job, state, or job type in a search
- [x] Health care: surgery, nursing, patient care, therapy, and medical offices
- [x] Certifications, shifts, and as-needed work for health jobs
- [x] Everyday work: retail, food, warehouse, trades, customer service, office, child care, cleaning, and security
- [x] Search by city or ZIP code and distance
- [x] Suggest similar work when a job title finds little
- [x] Hide jobs that need a degree
- [x] A link to the same search on USAJOBS
- [ ] Federal jobs inside the results, which needs a free USAJOBS key
- [ ] More hospitals
- [ ] More industries, chosen by where good public feeds exist
