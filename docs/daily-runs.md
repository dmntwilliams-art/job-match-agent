# Daily runs

A scheduled task runs this project every weekday morning. It started on December 30, 2026.

1. It reads the employers' public job feeds and keeps recent jobs that pass the [filter rules](how-it-works.md).
2. It scores what's left and saves the good ones to a private tracker.
3. It looks for new employers with a public feed, and adds up to 10 a day to the public list after checking that each feed works. It can add a few more that have paid internships open.
4. It adds one row to the [run log](../RUN_LOG.md). The row has counts only, never job titles, employers, or applications.
5. It reads new feedback and reports it. A person decides what to change.

The form, pay, resume review, distance, and federal tests (`test_form.py`, `test_pay.py`, `test_match.py`, `test_near.py`, and `test_federal.py`) also run each weekday. [`privacy_check.py`](../privacy_check.py) runs when the demo's code changes.

If something fails, the run finds the cause and tries again, up to 3 times. It can fix a small bug if every test and the privacy check pass, and it notes the change in the [project log](../PROJECT_LOG.md).

The runs never apply to a job, message anyone, or work around a human check. If a site says it's busy, they skip it for the day.

**Federal jobs:** a separate run on GitHub saves the public postings from USAJOBS every morning, before this one starts.
