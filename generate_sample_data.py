"""
Generate a SYNTHETIC sample dataset for this project.

The numbers are randomly generated (fixed seed) so that anyone can run and
reproduce the analysis. They do NOT come from any real channel.
To analyse a real channel, export your own data from YouTube Studio and
see "Using your own data" in the README.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- videos ---
N_VIDEOS = 120
grade_bands = ["1-3", "4-6", "7-9", "10-12"]
subjects_by_band = {
    "1-3": ["Mathematics", "Dari literature", "Science"],
    "4-6": ["Mathematics", "Dari literature", "Science"],
    "7-9": ["Mathematics", "Physics", "Chemistry", "Biology", "Dari literature"],
    "10-12": ["Mathematics", "Physics", "Chemistry", "Biology", "Dari literature"],
}
subject_factor = {
    "Mathematics": 1.5, "Physics": 1.1, "Chemistry": 0.9,
    "Biology": 0.9, "Dari literature": 0.7, "Science": 1.0,
}
band_factor = {"1-3": 0.8, "4-6": 1.0, "7-9": 1.2, "10-12": 1.3}

rows = []
start, end = pd.Timestamp("2025-11-01"), pd.Timestamp("2026-09-30")
span_days = (end - start).days
for i in range(1, N_VIDEOS + 1):
    band = str(rng.choice(grade_bands, p=[0.2, 0.25, 0.3, 0.25]))
    subject = str(rng.choice(subjects_by_band[band]))
    language = str(rng.choice(["Dari", "Pashto"], p=[0.8, 0.2]))
    duration = float(np.clip(rng.lognormal(mean=2.1, sigma=0.4), 3, 25))
    published = start + pd.Timedelta(days=int(rng.integers(0, span_days)))

    views = rng.lognormal(mean=5.6, sigma=0.7)
    views *= subject_factor[subject] * band_factor[band]
    views *= 0.7 if language == "Pashto" else 1.0
    views = int(max(views, 20))

    # Longer videos tend to keep a smaller share of the audience until the end.
    avg_view_pct = float(np.clip(0.62 - 0.012 * (duration - 8) + rng.normal(0, 0.06), 0.15, 0.90))
    watch_hours = views * duration * avg_view_pct / 60

    source = str(rng.choice(
        ["YouTube search", "Suggested videos", "External (WhatsApp/Facebook)", "Direct / playlist"],
        p=[0.40, 0.25, 0.25, 0.10],
    ))
    rows.append({
        "video_id": f"V{i:03d}",
        "grade_band": band,
        "subject": subject,
        "language": language,
        "duration_min": round(duration, 1),
        "published": published.date().isoformat(),
        "views_first_30d": views,
        "avg_view_pct": round(avg_view_pct * 100, 1),
        "watch_hours_first_30d": round(watch_hours, 1),
        "top_traffic_source": source,
    })
pd.DataFrame(rows).to_csv(OUT / "sample_video_stats.csv", index=False)

# --------------------------------------------------------------- monthly ---
months = pd.period_range("2025-11", "2026-10", freq="M")
subs = 800
m_rows = []
for k, m in enumerate(months):
    views = int(9000 * (1 + 0.08 * k) * rng.uniform(0.9, 1.1))
    new_subs = int(views * rng.uniform(0.010, 0.018))
    subs += new_subs
    m_rows.append({
        "month": str(m),
        "subscribers": subs,
        "new_subscribers": new_subs,
        "views": views,
        "watch_hours": round(views * rng.uniform(0.045, 0.060), 1),
        "pct_views_afghanistan": round(float(rng.uniform(55, 66)), 1),
        "pct_women_estimate": round(float(rng.uniform(36, 46)), 1),
    })
pd.DataFrame(m_rows).to_csv(OUT / "sample_monthly_stats.csv", index=False)

# --------------------------------------------------------------- country ---
countries = pd.DataFrame({
    "country": ["Afghanistan", "Iran", "Pakistan", "Germany", "France", "Turkey", "Other"],
    "pct_of_views": [60, 14, 8, 5, 3, 3, 7],
})
countries.to_csv(OUT / "sample_country_views.csv", index=False)

print("Sample data written to", OUT)
