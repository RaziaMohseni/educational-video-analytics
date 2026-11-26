# Educational Video Analytics

A small Python project that analyses the performance of an **educational YouTube channel**
(lessons by grade, subject and language) and turns the numbers into charts and a short report.

It was designed with channels that publish school lessons in **Dari and Pashto** in mind, but it works
for any educational channel.

> **Important:** the data in this repository is **synthetic (randomly generated)**.
> It is used only to demonstrate the method and does not describe any real channel.

## What it answers

- Which **subjects** and **grade bands** get the most views per video?
- Do **Dari** and **Pashto** videos perform differently?
- Does **video length** affect how much of a video people watch?
- Where do viewers come from (**traffic sources** and **countries**)?
- How do views and subscribers change **month by month**?

## Example output (synthetic data)

![Views by subject](charts/views_by_subject.png)
![Views by grade band](charts/views_by_grade_band.png)
![Retention by video length](charts/retention_by_duration.png)
![Monthly trend](charts/monthly_trend.png)

The full written summary is in [`report.md`](report.md).

## Project structure

```
educational-video-analytics/
├── data/                  # CSV files (synthetic sample data)
├── src/
│   ├── generate_sample_data.py   # creates the synthetic dataset
│   └── analyze.py                # analysis, charts and report
├── charts/                # generated charts (PNG)
├── report.md              # generated summary report
└── requirements.txt
```

## How to run

```bash
pip install -r requirements.txt
python src/generate_sample_data.py   # optional: regenerate the sample data
python src/analyze.py                # creates charts/ and report.md
```

## Using your own data

1. In **YouTube Studio**, go to *Analytics* and export your data (CSV / Google Sheets).
2. For each video, add the columns **grade_band, subject, language** by hand. YouTube does not provide them,
   but they are what makes topic comparison possible.
3. Arrange your files like the sample ones and run:

```bash
python src/analyze.py --data path/to/your/folder --prefix ""
```

Expected files: `video_stats.csv`, `monthly_stats.csv`, `country_views.csv`
(with the same column names as the `sample_*.csv` files).

## Data columns

`sample_video_stats.csv`

| column | meaning |
| --- | --- |
| video_id | anonymous ID of the video |
| grade_band | 1-3, 4-6, 7-9, 10-12 |
| subject | Mathematics, Physics, ... |
| language | Dari or Pashto |
| duration_min | length in minutes |
| published | publication date |
| views_first_30d | views in the first 30 days |
| avg_view_pct | average % of the video watched |
| watch_hours_first_30d | total watch time in hours |
| top_traffic_source | main source of views |

## Privacy notes

- Use **aggregated** data only. Do not publish personal information about viewers.
- YouTube's gender breakdown is an **estimate** based on viewers' profiles, so treat it as approximate.

## Tools

Python, pandas, matplotlib.

## Related learning

- Completed the course *Regression Analysis: Simplify Complex Data Relationships* (3 hours, Google Career Certificates content) via Maktabkhooneh, November 2026. [Certificate](https://maktabkhooneh.org/certificates/MK-RR765Z)
- Completed the course *Data Analysis With Pandas And NumPy In Python* (4 hours) via Maktabkhooneh, November 2026. [Certificate](https://maktabkhooneh.org/certificates/MK-HGAUYA)

## Author

Razia Mohseni, Computer Science student, Shahid Beheshti University.
