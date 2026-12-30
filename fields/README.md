# Field settings

Pick the file that matches the job you want. Each one has the job titles to look for and the titles to leave out.

| Field | File | Recent jobs, Dec. 30, 2026 |
|---|---|---|
| Software engineering | [software-engineering.json](software-engineering.json) | 378 |
| Cybersecurity | [cybersecurity.json](cybersecurity.json) | 164 |
| Data and AI | [data-ai.json](data-ai.json) | 175 |
| Cloud, DevOps, and site reliability | [cloud-devops.json](cloud-devops.json) | 79 |
| Help desk, systems, and networking | [it-support-networking.json](it-support-networking.json) | 114 |
| Architecture | [architecture.json](architecture.json) | 23 |
| Penetration testing and red team | [penetration-testing.json](penetration-testing.json) | 13 |
| Sales and customer success | [sales.json](sales.json) | 696 |
| Marketing and creative | [marketing.json](marketing.json) | 378 |
| Finance and accounting | [finance.json](finance.json) | 227 |
| HR and recruiting | [hr-recruiting.json](hr-recruiting.json) | 237 |
| Nursing | [nursing.json](nursing.json) | 440 |
| Therapy and behavioral health | [therapy.json](therapy.json) | 359 |
| Medical assisting and patient care | [patient-care.json](patient-care.json) | 271 |
| Medical office and billing | [medical-office.json](medical-office.json) | 69 |
| Surgery and operating room | [surgical.json](surgical.json) | 25 |
| Trades and maintenance | [trades.json](trades.json) | 157 |
| Office and admin | [office-admin.json](office-admin.json) | 85 |
| Cleaning and security | [cleaning-security.json](cleaning-security.json) | 78 |
| Warehouse and driving | [warehouse-driving.json](warehouse-driving.json) | 74 |
| Retail and stores | [retail.json](retail.json) | 67 |
| Customer service | [customer-service.json](customer-service.json) | 53 |
| Teaching and child care | [teaching-childcare.json](teaching-childcare.json) | 30 |
| Food service | [food-service.json](food-service.json) | 22 |

Counts are U.S. or remote jobs posted in the last 14 days, from 1,000 employers. Some jobs match more than one field. A job posted in several cities counts once.

## Use one

The easiest way is the [browser demo](https://colab.research.google.com/github/dmntwilliams-art/job-match-agent/blob/main/try_it.ipynb). To run it on your own computer instead:

From the main project folder, with Python 3 installed:

```
python3 find_jobs.py companies.it.example.csv fields/cloud-devops.json found.csv
```

Open `found.csv` to see the matches. To rank them, rate each job and use `rubric.it.example.json`, which allows engineering roles and sets no minimum pay.

## Change it

- **Your location:** edit [locations.us.json](locations.us.json) once and every field uses it. The default is anywhere in the U.S. or remote.
- **Job titles:** add or remove lines in `title_include` and `title_exclude`.
- **Companies:** add rows to `companies.it.example.csv`, `companies.business.example.csv`, or `companies.health.example.csv`. The demo reads all three.
- **Skills:** outside IT, edit the lists in `industry_skills.py`. `skill_set` in a field file picks which list to use.

## Known gaps

- Surgery is thin, because most large hospitals use hiring systems without a public feed.
- Certifications come from the wording of the posting. They might be required or only preferred.
- Sales, marketing, finance, and HR lean toward tech companies, because those are the employers with public feeds.
- Sales includes some store jobs, like sales associate.
- Matching uses the title and location only. Read the posting before you apply.
- A job listed as just "Remote" stays in, even if the employer means another country.
- The architecture file leaves out "solutions architect," because the ones found in testing were mostly at software vendors, where the job is often tied to sales. If you want those jobs, delete the `solutions? architect` line.
- Penetration testing jobs often stay open for months. With no age limit, the search finds 53 instead of 4. To see more, raise `max_age_days` in that file. Check that an older posting is still open before you apply.
- Standing ads like "future opportunity" and "evergreen" are left out, because they aren't a specific opening.
- Experience level, skills, and clearance are compared in the browser demo only, not in the main scripts.
