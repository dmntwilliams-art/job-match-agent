# Privacy

**I don't collect your information.** The tool has no server, account, sign-up, tracking, or database. There's nowhere for your details to come to me, so I can't see, keep, share, or sell them.

## Where your information goes

| What you enter | What happens to it |
|---|---|
| Resume | Read in your own Google Colab session for skills and stated years. The uploaded copy and its text are deleted right after. |
| Resume help for one job | Your file is read the same way. The page quotes your own lines back to you, then drops the file. The AI prompt it gives you holds job details, never your resume. If you paste your resume into an AI tool, that company's privacy rules apply. |
| Skills, years, clearance, job titles | Used in your session to compare jobs. Never sent to job sites, employers, or me. |
| Jobs you've already seen | Kept in your session. Saved to your own Google Drive only if you check **Remember_jobs_I_have_seen**. That file holds job links and dates, nothing about you. |

The only sites it asks for jobs are Greenhouse, Lever, Ashby, Workable, and SmartRecruiters. Those requests ask for public postings and include nothing you typed. It also downloads the project from GitHub, and a free PDF reader if your resume needs one.

The feedback form is separate. It's a Google Form, so I do see and keep what you write there. It doesn't ask for your name or email.

## What I can't control

- **Google runs the session.** You sign in with your Google account, and Google's own privacy terms cover that.
- **Saving a copy keeps your answers.** If you choose **File > Save a copy in Drive**, your form answers and results, including any resume lines shown, are saved in your Drive. Clear them before you share that copy.
- **Job links open real employer sites.** Once you click one or apply, that company's privacy rules apply.
- **Someone could copy this project and change it.** Only use the link on [the official page](../README.md), and [check it first](verify.md).

## Erase your info

Go to the **Erase my info** box, check **Yes_erase_it**, and press play. It clears your details from the session and deletes the Drive file if you made one. Then choose **Edit > Clear all outputs**. Closing the session with **Runtime > Disconnect and delete runtime** wipes the rest.

## Check it yourself

[privacy_check.py](../privacy_check.py) runs the demo with a made-up resume while recording every web request and every file it writes. It fails if a personal detail leaves, if an unlisted site is contacted, or if a file is saved. It tests the search without the Drive option.

```
python3 privacy_check.py
```

It passed on December 29, 2026: 77 web requests to 5 job sites, with nothing personal sent and nothing saved.

## Reporting a problem

Please don't put personal details or your resume in a [GitHub issue](https://github.com/dmntwilliams-art/job-match-agent/issues). Issues are public.

[Back to the main page](../README.md)
