"""
Analyse per-video and monthly statistics of an educational YouTube channel.

Usage:
    python src/analyze.py                      # uses the synthetic sample data
    python src/analyze.py --data my_data_dir   # uses your own CSV files

Outputs:
    charts/*.png   - charts
    report.md      - short written summary with simple suggestions
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def md_table(df: pd.DataFrame) -> str:
    """Render a DataFrame as a simple Markdown table."""
    header = "| " + " | ".join(df.columns) + " |"
    sep = "| " + " | ".join("---" for _ in df.columns) + " |"
    body = ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, sep, *body])


def save_bar(series, title, ylabel, path, color="#2a6f97"):
    ax = series.plot(kind="bar", color=color, figsize=(7, 4))
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(path, dpi=130)
    plt.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(ROOT / "data"), help="folder with the CSV files")
    parser.add_argument("--prefix", default="sample_", help="file name prefix (default: sample_)")
    args = parser.parse_args()

    data_dir = Path(args.data)
    videos = pd.read_csv(data_dir / f"{args.prefix}video_stats.csv", parse_dates=["published"])
    monthly = pd.read_csv(data_dir / f"{args.prefix}monthly_stats.csv")
    countries = pd.read_csv(data_dir / f"{args.prefix}country_views.csv")

    charts = ROOT / "charts"
    charts.mkdir(exist_ok=True)

    # ---- 1. Top 10 videos --------------------------------------------------
    top10 = (videos.sort_values("views_first_30d", ascending=False)
             .head(10)[["video_id", "grade_band", "subject", "language", "views_first_30d", "avg_view_pct"]])

    # ---- 2. Views per video by subject and grade band ---------------------
    by_subject = videos.groupby("subject")["views_first_30d"].mean().sort_values(ascending=False)
    save_bar(by_subject.round(0), "Average views per video (first 30 days) by subject",
             "Views", charts / "views_by_subject.png")

    by_band = videos.groupby("grade_band")["views_first_30d"].mean()
    save_bar(by_band.round(0), "Average views per video by grade band",
             "Views", charts / "views_by_grade_band.png", color="#52b788")

    # ---- 3. Dari vs Pashto ------------------------------------------------
    by_lang = videos.groupby("language").agg(
        videos=("video_id", "count"),
        avg_views=("views_first_30d", "mean"),
        avg_view_pct=("avg_view_pct", "mean"),
    ).round(1)
    save_bar(by_lang["avg_views"], "Average views per video: Dari vs Pashto",
             "Views", charts / "views_by_language.png", color="#e76f51")

    # ---- 4. Duration vs retention ----------------------------------------
    videos["duration_bucket"] = pd.cut(videos["duration_min"], bins=[0, 6, 10, 15, 30],
                                       labels=["<6 min", "6-10 min", "10-15 min", ">15 min"])
    retention = videos.groupby("duration_bucket", observed=True)["avg_view_pct"].mean().round(1)
    save_bar(retention, "Average % of video watched, by video length",
             "% of video watched", charts / "retention_by_duration.png", color="#f4a261")

    # ---- 5. Traffic sources ----------------------------------------------
    sources = videos.groupby("top_traffic_source")["views_first_30d"].sum().sort_values(ascending=False)
    save_bar(sources, "Views by main traffic source", "Views",
             charts / "views_by_source.png", color="#6d597a")

    # ---- 6. Monthly trend ------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(8, 4))
    ax1.plot(monthly["month"], monthly["views"], marker="o", color="#2a6f97", label="Views")
    ax1.set_ylabel("Views")
    ax2 = ax1.twinx()
    ax2.plot(monthly["month"], monthly["subscribers"], marker="s", color="#e76f51", label="Subscribers")
    ax2.set_ylabel("Subscribers")
    ax1.set_title("Monthly views and total subscribers")
    ax1.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(charts / "monthly_trend.png", dpi=130)
    plt.close(fig)

    # ---- 7. Viewer countries ---------------------------------------------
    ax = countries.set_index("country")["pct_of_views"].plot(kind="barh", color="#264653", figsize=(7, 4))
    ax.set_title("Share of views by country (%)")
    ax.set_xlabel("% of views")
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(charts / "views_by_country.png", dpi=130)
    plt.close()

    # ---- Written report --------------------------------------------------
    best_subject = by_subject.index[0]
    weakest_subject = by_subject.index[-1]
    best_band = by_band.idxmax()
    best_length = retention.idxmax()
    top_source = sources.index[0]
    non_af = 100 - countries.loc[countries["country"] == "Afghanistan", "pct_of_views"].iloc[0]
    growth = (monthly["views"].iloc[-1] / monthly["views"].iloc[0] - 1) * 100

    report = f"""# Channel analytics report (sample data)

> The numbers in this report come from a **synthetic sample dataset**.
> They are used only to demonstrate the method.

## Key findings
- **{len(videos)} videos** analysed; total views in the first 30 days: **{int(videos['views_first_30d'].sum()):,}**.
- Best subject per video: **{best_subject}**; weakest: **{weakest_subject}**.
- Best grade band per video: **{best_band}**.
- Videos of **{best_length}** keep the largest share of viewers until the end.
- Main traffic source by views: **{top_source}**.
- About **{non_af:.0f}%** of views come from outside Afghanistan.
- Monthly views changed by **{growth:+.0f}%** between the first and last month.

## Top 10 videos
{md_table(top10)}

## Dari vs Pashto
{md_table(by_lang.reset_index())}

## Simple suggestions
1. Track every video separately, with its **grade, subject and language**, so topics can be compared.
2. Make more videos in the subjects and grade bands that perform best, and check why weaker ones perform less (title, thumbnail, length).
3. Watch the **length** of videos: where viewers stop watching shows what to shorten or split.
4. Look at **countries beyond Afghanistan**: they may be an important audience.
5. Treat the gender breakdown as an estimate, and publish only summarised data to protect viewers' privacy.

Charts are in the `charts/` folder.
"""
    (ROOT / "report.md").write_text(report, encoding="utf-8")
    print("Done. See report.md and the charts/ folder.")


if __name__ == "__main__":
    main()
