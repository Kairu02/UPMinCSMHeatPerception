<img width="1747" height="894" alt="image" src="https://github.com/user-attachments/assets/7c0f5cb4-9a98-42e1-87ad-8d68345edbf7" />![Alt text](assets\demonstration.gif)

# UPMinCSMHeatPerception

A citizen science project for our Science, Technology and Society class. We study classroom heat index, perceived thermal comfort, and classroom use in the College of Science and Mathematics (CSM), UP Mindanao.

**Live site:** https://csmheatperception.streamlit.app

## Objectives

1. Engage student volunteers in documenting cooling facilities and monitoring the thermal conditions of CSM classrooms.
2. Assess students' perceived thermal comfort and classroom preferences.
3. Examine how measured heat index relates to comfort and classroom use.
4. Develop recommendations for improving classroom conditions and student spaces.

## Data

| Source | Description |
|---|---|
| Survey | 16 student respondents, 27 rooms |
| Room measurements | Temperature, relative humidity, and heat index for 16 rooms |
| Room cooling | Approximate size and air-conditioner capacity for 15 rooms |

## Key findings

* Room 227 had the highest mean comfort among rooms with at least 5 ratings. Room 222 had the lowest.
* Room 126, the chemistry lab, had the highest heat index (35.0 °C, PAGASA Extreme Caution).
* Higher comfort ratings generally went with greater willingness to stay.
* Heat index had weak negative rank correlations with comfort (-0.21) and willingness (-0.35) across 13 rooms. The data do not show a clear relationship.

## Methods

* Comfort and willingness answers are coded from -2 to +2 and averaged per room.
* Only ratings from respondents who reported staying in a room are used.
* Uncertainty in mean comfort is shown with 95% bootstrap intervals (5,000 resamples).
* Heat index values recorded by the group are checked against the US National Weather Service equation. Correlations use the recalculated values.
* Relationships are measured with Spearman rank correlation.

## Repository structure

```
app.py                          Streamlit site
charts.py                       Shared data and chart functions
sections.py                     Overview, cooling, contribution, and conclusion content
01_data_cleaning.ipynb          Data cleaning and preparation
02_results_presentation.ipynb   Results by section
data/raw/                       Room measurement and cooling inputs
data/clean/                     Cleaned tables used by the site
assets/                         Survey QR code
requirements.txt                Python packages
```

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The site and `02_results_presentation.ipynb` use the cleaned data in `data/clean/`.

`01_data_cleaning.ipynb` also needs the raw survey export saved as `data/raw/survey_responses.csv`. This file is not included in the repository to protect respondents.

## Privacy

* Participation in the survey was voluntary and required consent.
* Timestamps and free text answers are not included in the cleaned data.
* Respondents are identified only by codes.
* Degree program and year level are reported as separate counts and are not linked to ratings.

## Limitations

* The sample is small and uses non-probability sampling. It has no 1st year respondents.
* Survey ratings and room measurements were not collected at the same time.
* Measurement dates, times, and repeat readings are not recorded in the dataset.
* Not all surveyed rooms were measured.
* The heat index assumes shade and a walking person in light wind, so indoor health categories need caution.
