# IT field settings

Pick the file that matches the job you want. Each one has the job titles to look for and the titles to leave out.

| Field | File | Recent jobs, Dec. 29, 2026 |
|---|---|---|
| Software engineering | [software-engineering.json](software-engineering.json) | 205 |
| Cybersecurity | [cybersecurity.json](cybersecurity.json) | 88 |
| Data and AI | [data-ai.json](data-ai.json) | 58 |
| Cloud, DevOps, and site reliability | [cloud-devops.json](cloud-devops.json) | 32 |
| Help desk, systems, and networking | [it-support-networking.json](it-support-networking.json) | 34 |
| Architecture | [architecture.json](architecture.json) | 7 |
| Penetration testing and red team | [penetration-testing.json](penetration-testing.json) | 7 |

Counts are U.S. or remote jobs posted in the last 14 days, from 240 employers. Some jobs match more than one field.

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
- **Companies:** add rows to `companies.it.example.csv`.

## Known gaps

- Matching uses the title and location only. Read the posting before you apply.
- A job listed as just "Remote" stays in, even if the employer means another country.
- The architecture file leaves out "solutions architect," because the ones found in testing were mostly at software vendors, where the job is often tied to sales. If you want those jobs, delete the `solutions? architect` line.
- Penetration testing jobs often stay open for months. With no age limit, the search finds 53 instead of 4. To see more, raise `max_age_days` in that file. Check that an older posting is still open before you apply.
- Standing ads like "future opportunity" and "evergreen" are left out, because they aren't a specific opening.
- Experience level, skills, and clearance are compared in the browser demo only, not in the main scripts.
