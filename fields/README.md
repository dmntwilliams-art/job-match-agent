# IT field settings

Pick the file that matches the job you want. Each one has the job titles to look for and the titles to leave out.

| Field | File | Recent jobs, Dec. 29, 2026 |
|---|---|---|
| Software engineering | [software-engineering.json](software-engineering.json) | 150 |
| Cybersecurity | [cybersecurity.json](cybersecurity.json) | 50 |
| Data and AI | [data-ai.json](data-ai.json) | 41 |
| Cloud, DevOps, and site reliability | [cloud-devops.json](cloud-devops.json) | 20 |
| Help desk, systems, and networking | [it-support-networking.json](it-support-networking.json) | 17 |
| Penetration testing and red team | [penetration-testing.json](penetration-testing.json) | 3 |
| Architecture | [architecture.json](architecture.json) | 1 |

Counts are U.S. or remote jobs posted in the last 14 days, from 106 company feeds. Some jobs match more than one field. The starter company list in this repo is shorter, so it finds fewer.

## Use one

From the main project folder, with Python 3 installed:

```
python3 find_jobs.py companies.it.example.csv fields/cloud-devops.json found.csv
```

Open `found.csv` to see the matches. To rank them, rate each job and use `rubric.it.example.json`, which allows engineering roles and sets no minimum pay.

## Change it

- **Your location:** edit [locations.us.json](locations.us.json) once and every field uses it. The default is anywhere in the U.S. or remote.
- **Job titles:** add or remove lines in `title_include` and `title_exclude`.
- **Companies:** add rows to `companies.it.example.csv`.

## Known gaps

- Matching uses the title and location only. Read the posting before you apply.
- A job listed as just "Remote" stays in, even if the employer means another country.
- The architecture file leaves out "solutions architect," because the ones found in testing were mostly at software vendors, where the job is often tied to sales. If you want those jobs, delete the `solutions? architect` line.
- Penetration testing and architecture need more company feeds.
- There are no filters for experience level or certifications yet.
