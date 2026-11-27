STA304 - Group Project

The Impact of Syllabus Assessment Weightings on Academic Performance

## STA304 Shiny App

**The Impact of Syllabus Assessment Weightings on Academic Performance**

This Python Shiny app presents the study's three main research questions interactively:

- perceived fairness in exam-heavy versus non-exam-heavy courses,
- relationships among stress and competing deadlines, fairness, and control,
- study routines across deadline patterns.

### Run locally

```bash
python3 -m pip install -r requirements.txt
python3 data_prep.py
python3 -m shiny run app.py --reload
```

Open the local URL printed by Shiny.

### Data privacy

`data-raw/survey_raw.csv` contains the original username export and is intentionally ignored. The public app uses only `data/survey_clean.csv`, which replaces identities with anonymous respondent numbers and contains no `studentID` column.

Before making this repository public, verify that the raw CSV and usernames have never appeared in git history. If they have, rewrite or re-create the repository history as advised by the TA.

### Team

Isabel Campuzano, Harsh Dhabalia, Kashish Panchal, Mughil Saravanakumar
