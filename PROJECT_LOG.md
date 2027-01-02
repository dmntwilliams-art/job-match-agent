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

## 2026-12-29: Tracker, company list, and apply rules

**Goal:** Grow to about 1,000 companies and find out which ones permit automated applications.

- Moved real results into a private tracker outside this repo.
- Started a private company list from the US firms on an industry ranking of managed security providers.
- Added APPLY_RULES.md. A site needs written permission to reach AUTO.
- Checked four sites and systems. None is confirmed to permit automatic submission.

**What this changed:** Reading jobs can grow to many companies. Submitting can't, so a person submits for now.

**Next**

- Record which application system each company uses.
- Read jobs from public job feeds instead of searching one company at a time.
- Add companies in batches and check rules before each batch.

## 2026-12-29: Weekday run scheduled

- Scheduled a weekday run that searches, filters, scores, and logs new jobs without a prompt.
- Each run can also add up to 10 companies and check the application system and rules for up to 5.
- Limited the run on purpose: no applications, sign-ins, messages, LinkedIn automation, or human verification attempts.
- Repeat jobs are matched on company and title, because job board links change with each search.

**Next**

- Review the first week of runs for bad matches and missed jobs.

## 2026-12-29: Direct employer feeds

- Added find_jobs.py, which reads public job feeds from Greenhouse, Lever, and Ashby. It reads listings and never opens an application.
- First run read 21,778 open jobs from 106 company feeds. Title and location filters kept 53.
- Read the 10 most promising in full. Logged 5 and dropped 1 for clearance level.

**What I learned**

- One pass over the feeds found stronger matches than the job board searches did.
- Applying everywhere can backfire. One employer limits candidates to 3 applications in 6 months, so ranking matters more than volume.

## 2026-12-29: Two-week limit

- Made posting age a hard rule. Anything older than 14 days is dropped, and so is any job with no posting date.
- Within the two weeks, newer jobs score higher: 0 to 3 days, 4 to 7 days, then 8 to 14 days.
- Added RUN_LOG.md so each run records its own results. It holds counts only.

## 2026-12-29: Who the project helps

- Added a README section on who can use this today, who could with new settings, and who it doesn't fit yet.
- Limited the claims to what's been tested. So far that's cybersecurity, AI governance, and related roles in the U.S.

## 2026-12-29: Plan to cover all of IT

- Decided to expand from cybersecurity and AI governance to the whole IT field.
- Tested seven IT fields against the current feeds and found 177 recent jobs at 42 companies.
- Coverage is uneven: 103 software engineering jobs, but only 2 in penetration testing. More sources come before more features.
- Added ROADMAP.md with the results and what has to be built.

## 2026-12-29: Settings for seven IT fields

- Added a settings file for each field, one shared location file, a starter company list, and a rubric that allows engineering roles.
- Widened the location rules from the D.C. area and remote to the whole U.S.
- Results: 268 different recent jobs at 56 companies, up from 177 at 42 in the trial. Most of the increase comes from the wider location rules.
- Fixed bad matches found in testing: chip design jobs labeled "SOC," building security jobs, and jobs marked "Remote" with another country in the title.
- Architecture dropped from 18 to 1 after removing solutions architect jobs, many of them tied to sales.

## 2026-12-29: Security firms and government contractors

- Checked 147 managed security providers from the company list, plus about 90 consulting firms and contractors, for public job feeds.
- Added 47 feeds with 3,707 open jobs. Only 10 came from the 147 providers, so most of them use a hiring system this project can't read yet, or a feed name I didn't find.
- Checked short feed names by reading the postings. Left out two that belonged to other companies.
- Totals went from 268 recent jobs at 56 companies to 320 at 73. IT support gained the most ground, from 17 to 28.
- Found that the 14-day limit hides most penetration testing jobs. 53 matched with no age limit, 4 with it.

## 2026-12-29: Other hiring systems

- Looked up which hiring systems a sample of security firms use. Seven firms used seven different setups: Workday, Dayforce, UKG Ready, JazzHR, Workable, Paylocity, and a plain web page.
- Workable and SmartRecruiters document public job feeds that need no login. They're next to add.
- Not built yet. Both need to be tested on live jobs first.
- No single system covers most of these firms, so some will still need a web search.

## 2026-12-29: Browser demo and two more hiring systems

- Added try_it.ipynb, a page that runs in Google Colab. Pick a field, press play, and see recent jobs. Nothing to install.
- The demo's code returned 25 cybersecurity jobs in 47 seconds in a local test. The page loads in Colab, but a full run there hasn't been checked yet.
- Added support for Workable and SmartRecruiters.
- The payoff was small: 3 more firms, 39 open jobs, and 1 new match. Adding hiring systems one at a time isn't a fast way to reach small service providers.
- Workable limits how fast it can be read. The finder now waits and tries again when a site says to slow down, then moves on.

## 2026-12-29: New look

- Added a banner with my logo, a flowchart, and a shorter main page.
- Moved scoring, safeguards, and known limits to docs/how-it-works.md.

## 2026-12-29: Personal search and experience match

- The browser demo now takes job titles, words to skip, state, work type, level, and age.
- Added an experience match. It reads each posting for years, degree, clearance, and about 100 common skills, then shows Strong, Possible, or Stretch.
- First version rated good fits too low, because postings list far more tools than anyone has. Loosened the skills cutoff after reading results against real postings.
- Every search marks jobs the person hasn't seen. Saving that between visits is off by default, because it needs access to Google Drive.
- Added docs/verify.md so people can check the link and code before running it.
- Fixed jobs in countries like Estonia showing up as U.S. remote.

## 2026-12-29: Fixed the demo loading an old copy

- The first real run in Colab failed. A page left open from an earlier visit kept its old copy of the project, which didn't have the new files.
- The demo now gets the latest version every time someone presses play.

## 2026-12-29: Boolean search and optional resume

- Job titles now take AND, OR, NOT, brackets, quotes, and a star for any ending. About 60 short forms work too, like "sre" for site reliability.
- Whole words match by default. Before this, "soc" could match "social."
- People can upload a resume (PDF, Word, or text) to fill in skills and stated years. It's off by default, read in the person's own session, and the uploaded copy is deleted.
- It doesn't guess total years from job dates, because overlapping jobs and gaps make that unreliable.
- Searches can go past 14 days, up to any time.

## 2026-12-29: Privacy check

- Traced where personal details go. Found that the raw resume stayed in session memory after it was read, and fixed it so only skills and years are kept.
- Added privacy_check.py, which runs the demo with a made-up resume and fails if anything personal leaves or gets saved.
- Added a privacy page and an "Erase my info" button. The page also says what I can't control, like Google's own terms.
- Testing the published copy caught a missing file: the rule that keeps resumes off GitHub had also blocked the code that reads them.

## 2026-12-29: Shorter results, resume help, and feedback

- First full run in Colab with a real resume worked, and showed three problems:
  - A lone star in the skills box counted as every skill.
  - "AI, SOC, cyber analyst" matched any title with "AI," including a sales job. It's now read as three kinds of analyst.
  - A "future opportunities" ad showed up as a real job.
- Results are shorter now, with extra information under Details. Weaker matches are hidden by default.
- Added resume help for one job. It sorts the person's own lines and flags gaps. It doesn't write new claims.
- Added a feedback page and form.

## 2026-12-29: Made the page easier for beginners

- Cut the first screen from 13 settings to 5. It's now Step 1 (find jobs) and Step 2 (resume help), with everything else in an optional box.
- Found that Colab's "Run all" would have erased people's results. Erasing now needs a checkbox.
- Every mistake I could think of gets a plain message with what to do next: no resume picked, wrong file type, steps out of order, no matches.
- Results stack into cards on small screens.

## 2026-12-29: 240 employers

- Grew the public employer list from 65 to 240. Checked names by hand and left out feeds that belong to other companies or only hire outside the U.S.
- Recent IT matches went from 320 to 410 across all seven fields.
- Reads several hiring systems at once now, with a small limit on each. A full search took 33 seconds, down from about 50, with almost four times the employers.

## 2026-12-29: The daily run does more

- The weekday run now reads all five hiring systems.
- It adds new employers with working feeds to the public list, up to 10 a day.
- It reports new feedback from GitHub each morning. It only reads it and never replies.

## 2026-12-29: Feedback form

- Added a Google Form that anyone can fill out without an account. It's linked under every set of results, on the main page, and at the bottom of the demo.

## 2026-12-30: Sales, marketing, finance, and HR

- Added four fields outside IT. Each has its own skills list, so an accountant is compared on things like GAAP and NetSuite, not firewalls.
- Added 158 employers, found through workplace rankings and well-known names in each field. That makes 398. I read postings from the ones with common names, and left out feeds that belong to someone else.
- A job posted in several cities now shows once with every city listed. That lowered some counts. Software engineering went from 205 to 188.
- Fixed location mistakes. "Toronto, CA" was read as California, and Bogota, DC as Washington.
- Added a list of other job boards by field.
- Checked matching with made-up skills. Nobody who works in these fields has tested it yet.

## 2026-12-30: Pay, entry level, and job type

- Looked at Built In, eFinancialCareers, Mediabistro, and the AICPA job board to see what they give job seekers that this didn't.
- Most of them show pay on each job. This often said "Pay not listed," because employers put it in the posting instead of the feed. In a sample of 250 jobs, 56 showed pay. Now it reads the posting too. In a full test of all 11 fields, 656 of 770 listed jobs showed pay.
- Added entry level, job type, and lowest pay to More options. The first screen didn't change.
- Added `test_pay.py`, so a later change can't quietly break pay.
- Not built: job alerts and saved jobs. Both need to store something about the person, so they need a privacy plan first.

## 2026-12-30: 480 employers and one search box

- Searched for articles and open lists that show who's hiring in these fields. Tested about 300 names against live feeds and added 82 employers. Each one had a recent U.S. job in one of the 11 fields that day.
- One source was [open-jobs-data](https://github.com/ConorsCode/open-jobs-data) (MIT license), an open list of employers and their job feeds.
- The test on all 480 employers read 49,590 open jobs and found 1,120 different recent matches. It took about a minute.
- Combined the field and job title boxes. People can start typing or pick from the list. "Accounting," "HR," "MD," and small typos all work.
- `find_jobs.py` now reads several hiring systems at once, like the demo does.
- Found six more hiring systems with documented public feeds. They're next.

## 2026-12-30: Health care and 1,000 employers

- Reached 1,000 employers. Most of the new ones came from the [ATS Company Directory](https://datahub.io/lastroundai-hiring-data/lastroundai-hiring-data/ats-directory) by LastRound AI ([their pay study](https://lastroundai.com/blog/salary-transparency-study-2026), CC BY 4.0). I checked about 8,200 of its employers against live feeds and kept a selection with recent U.S. jobs. Changes: names cleaned up, and staffing agencies, vet clinics, and closed boards left out.
- One hiring system asked for fewer requests partway through, so I stopped there. About 1,200 employers are left to check another day.
- The full test read 87,950 open jobs and found 3,572 different recent matches in 74 seconds.
- Added five health care fields, starting with surgery. Results show certifications, as-needed (PRN) work, and shifts.
- "Surgical assistant" is two different jobs, so ones at oral surgery offices are labeled.
- People can search several jobs, states, and job types at once.
- Fixed mix-ups: "CST" is a surgical certification and a time zone, and "OR" is an operating room and a word.
- Surgery is still thin, with 25 recent jobs. Most big hospitals use hiring systems without a public feed.

## 2026-12-30: See more jobs

- Added a **See more jobs** box. It adds the next 150 postings from the same search, then looks back 30, 60, and 90 days.
- Weaker matches used to be hidden with only a count. Now they're under a line people can open.
- In a test with saved job lists, a cybersecurity search in D.C., Maryland, and Virginia went from 82 jobs to 390 over three presses, with no repeats.
- Added two more state boxes, so people can pick up to three states from the list. Typing several with commas still works. The heading now says which states were searched.

## 2026-12-30: Everyday jobs

- Added eight fields: retail, food service, warehouse and driving, trades, customer service, office, teaching and child care, and cleaning and security. That makes 24.
- These jobs were already in the feeds, just not labeled. The same test now finds 4,075 different recent matches, up from 3,572.
- Added 13 job titles to the list, like electrician, nanny, and security guard, and 39 everyday skills, like forklift, cash handling, and HVAC.
- Food service, teaching, and retail are still thin. Many of those employers use hiring systems without a public feed.

## 2026-12-30: Daily runs documented

- Added [a page](docs/daily-runs.md) on what runs every weekday, what it updates, and what it never does.
- The form and pay tests now run each weekday too.

## 2026-12-30: Clearer first step

- The resume option moved to the top of Step 1 with its own heading, and results now show a bright reminder when no resume was added.
- The job box starts blank, so nobody searches cybersecurity by accident.
- Half-typed jobs work. "surg" finds surgeon, surgical, and surgery.
- Fixed "teach," which was being read as "tech" and showing computer support jobs.

## 2026-12-30: Full resume review

- Step 2 now sums up the job in a few lines and grades the whole resume against the posting, A to D. Before, it only compared skills.
- Each requirement shows as "You have this," "You're close," or "I didn't find this," with the exact line from the resume.
- It also checks the resume itself: contact details, sections, numbers, weak openings, length, and dates.
- Jobs in other countries stay out of the results, even when the posting says "Vilnius; Remote" or pays in euros. Dozens had been getting through.
- Added `test_match.py`, which checks the grades, the quotes, and the places. It needs no internet.

## 2026-12-30: Plain questions and 18 more kinds of work

- Step 2 now asks about gaps as plain questions, like "Have you managed a team of sales reps?", and shows how to start the resume line. Lines that only introduce or describe the company don't count as requirements anymore.
- Added 18 fields: engineering, legal, compliance and policy, operations, project and product management, design, science, manufacturing, construction, auto repair, real estate, social services, hospitality, doctors and other providers, solutions engineering, internships, and babysitting and pet care.
- Added 65 employers with store, restaurant, school, and care jobs. Chains now show each store's job separately.

## 2026-12-30: Fair grades for students

- A posting that wants someone "currently enrolled" now counts being in school as a match. Before, it counted as a missing degree.
- It compares majors and GPA when the posting names them.
- "DaVinci Resolve," a video editor, is no longer read as robotic surgery.

## 2026-12-31: Distance, similar work, and federal jobs

- Search near a city or ZIP code, from 10 to 100 miles. Jobs just over a state line count, and each result shows how far it is. The lookup uses two files in `places/`, so where someone lives is never sent anywhere.
- When a job title finds fewer than 8 jobs, the results name the kind of work it belongs to, like "Food service" for barista.
- **More options** can hide jobs that need a bachelor's degree. Jobs that accept experience instead still show.
- Every search has a link to the same search on USAJOBS. It opens only if you click it.
- Searching for a cashier, crew member, cook, barista, server, stocker, or warehouse associate now also finds the other names employers use, like "team member" or "store associate."
- Added 46 employers, for 1,118 in total: gas stations, clothing, eye care, hotels, gyms, phone stores, schools, senior care, and hospitals. Each feed was checked first, and accounts that only looked like a big brand were left out.
- Added `test_near.py`, which checks places and distances.

City data: [US-Cities-Database](https://github.com/kelvins/US-Cities-Database) by kelvins (MIT). ZIP code data: [free_zipcode_data](https://github.com/midwire/free_zipcode_data) by midwire, from [GeoNames](https://www.geonames.org) (CC BY 4.0).

## 2026-12-31: Federal jobs and sorting

- Federal jobs now show with everyone else's. The first run saved 6,347 public postings.
- GitHub reads USAJOBS once a day with a key kept in the repository's secrets, and saves the postings to the `federal-jobs` branch. The demo reads that file, so no key and no search ever leaves a person's session.
- Closed announcements are left out, and the whole list is ignored if it's more than 5 days old.
- Bases use the location USAJOBS gives, so distance works for places that aren't cities.
- **More options** can sort by best match, newest, closest, highest pay, or closing soon.
- Added `test_federal.py`.

## 2026-12-31: Government and leadership jobs

- Added two fields: government and public service, and management and leadership. That makes 44.
- A check of 60,819 recent U.S. postings showed that about one in four matched no field. Store, restaurant, driving, and patient care titles now catch more, like "sales advisor," "pizza maker," and "delivery expert."

## 2026-12-31: 1,135 employers

- The weekday run added 13 employers, and 4 more were added later in the day: Blank Street, SIXT, Western Digital, and Window Nation. The list went from 1,118 to 1,135.

## 2026-12-31: 1,354 employers

- Added 219 local and regional employers from every state and DC, in trades, factories, health care, home care, schools, engineering, insurance, and more. Each feed was read first and had a job posted in the last 30 days.
- Added 11 more the same night: 9 health clinic groups and 2 casino resorts. That makes 1,365.

## 2027-01-01: 1,368 employers

- The weekday run added 3 employers, 1 of them with internships. The list went from 1,365 to 1,368.
