# STA304 Group Project

## The Impact of Syllabus Assessment Weightings on Academic Performance

## Live app

[Open the deployed STA304 Shiny app](https://harsh-dhabalia-sta304-group-26.share.connect.posit.cloud).

## App overview

The Python Shiny app presents three interactive analyses:

- **Perceived fairness:** compares students' paired fairness ratings for exam-heavy and non-exam-heavy courses.
- **Stress and deadlines:** explores relationships between stress, competing deadlines, fairness, and control, with optional regression and confidence bands.
- **Study routine:** compares study routines across assessment deadline patterns and reports a permutation chi-square test.

The **About** tab describes the study, research questions, sampling approach, and limitations.

## Run locally

Use Python 3.11 and install the app dependencies:

```bash
python3 -m pip install -r requirements.txt
python3 -m shiny run app.py --reload
```

Open the local URL printed by Shiny. The app reads its data from `data/survey_clean.csv`.

Run the test suite with:

```bash
python3 -m unittest discover -s tests
```

## Data privacy

`data-raw/survey_raw.csv` is intentionally excluded from git. It is needed only to regenerate the anonymized `data/survey_clean.csv` using `python3 data_prep.py`; it is not required to run the app. The app and deployment use the cleaned CSV, which assigns respondent numbers and removes the `studentID` column.

Before making this repository public, verify that the raw CSV and identifying information have never appeared in git history. If they have, rewrite or re-create the repository history as advised by the TA.

## Team

Isabel Campuzano, Harsh Dhabalia, Kashish Panchal, and Mughil Saravanakumar
