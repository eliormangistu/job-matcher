import ast
import json
import os
from collections import Counter
import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from sqlalchemy import create_engine

try:
    from app.core.config import DATABASE_URL
except ImportError:
    DATABASE_URL = os.getenv("DATABASE_URL")


def _parse_list_col(val) -> list[str]:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return []
    if isinstance(val, list):
        return [str(s).strip() for s in val if str(s).strip()]
    if isinstance(val, str):
        s = val.strip()
        if not s or s == "[]":
            return []
        for parser in (json.loads, ast.literal_eval):
            try:
                parsed = parser(s)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except Exception:
                pass
        return [part.strip().strip("'\"") for part in s.split(",") if part.strip()]
    return [str(val).strip()]


def _experience_tier(val) -> str:
    if val is None or pd.isna(val):
        return "Unspecified"
    try:
        yrs = float(val)
    except (ValueError, TypeError):
        return "Unspecified"
    if yrs <= 1:
        return "Junior / 0-1 yrs"
    if yrs <= 4:
        return "Mid / 2-4 yrs"
    return "Senior / 5+ yrs"


def _extract_period(val) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "Unknown"
    dt = pd.to_datetime(val, errors="coerce")
    if pd.notna(dt):
        return dt.strftime("%Y-%m")
    return str(val)[:10]


def _format_cell(val):
    if isinstance(val, (list, dict)):
        return json.dumps(val, ensure_ascii=False, default=str)
    return val


def _load_jobs_df(
    table_name: str = "jobs", snapshot_csv: str = "jobs_raw_snapshot.csv"
) -> pd.DataFrame:
    if DATABASE_URL:
        engine = create_engine(DATABASE_URL)
        df = pd.read_sql(f"SELECT * FROM {table_name}", engine)
    elif os.path.exists(snapshot_csv):
        df = pd.read_csv(snapshot_csv)
    else:
        raise RuntimeError("Neither DATABASE_URL nor jobs_raw_snapshot.csv was found.")

    for col in df.columns:
        if isinstance(df[col].dtype, pd.DatetimeTZDtype):
            df[col] = df[col].dt.tz_localize(None)
    return df


def build_portfolio_excel(
    table_name: str = "jobs",
    output_path: str = "reports/analytics/jobs_analyst_portfolio.xlsx",
):
    df = _load_jobs_df(table_name=table_name)
    total_jobs = len(df)

    # 1. Data Profiling
    profiling_df = pd.DataFrame(
        {
            "Column Name": df.columns,
            "Data Type": [str(t) for t in df.dtypes],
            "Total Rows": total_jobs,
            "Non-Null Count": [
                int(
                    df[c]
                    .map(
                        lambda x: (
                            x is not None and not (isinstance(x, float) and pd.isna(x))
                        )
                    )
                    .sum()
                )
                for c in df.columns
            ],
            "Null Count": [
                int(
                    df[c]
                    .map(lambda x: x is None or (isinstance(x, float) and pd.isna(x)))
                    .sum()
                )
                for c in df.columns
            ],
            "Sample Value": [
                str(_format_cell(df[c].dropna().iloc[0]))[:90]
                if df[c].dropna().shape[0] > 0
                else "NULL"
                for c in df.columns
            ],
        }
    )
    profiling_df["Null %"] = (
        (profiling_df["Null Count"] / total_jobs * 100).round(2) if total_jobs else 0
    )

    # 2. Cleaned & Enriched Jobs (exact engineered columns starting at col R = 18)
    cleaned_df = df.copy()
    parsed_skills = (
        cleaned_df["required_skills"].map(_parse_list_col)
        if "required_skills" in cleaned_df.columns
        else pd.Series([[]] * total_jobs)
    )
    parsed_locations = (
        cleaned_df["location"].map(_parse_list_col)
        if "location" in cleaned_df.columns
        else pd.Series([[]] * total_jobs)
    )

    cleaned_df["field_clean"] = (  # Col R (18)
        cleaned_df["field"]
        .fillna("Unspecified")
        .astype(str)
        .str.strip()
        .replace("", "Unspecified")
        if "field" in cleaned_df.columns
        else "Unspecified"
    )
    cleaned_df["company_clean"] = (  # Col S (19)
        cleaned_df["company"]
        .fillna("Unspecified")
        .astype(str)
        .str.strip()
        .replace("", "Unspecified")
        if "company" in cleaned_df.columns
        else "Unspecified"
    )
    cleaned_df["work_mode"] = (  # Col T (20)
        cleaned_df["remote"]
        .map({True: "Remote", False: "On-site / Hybrid"})
        .fillna("Unspecified")
        if "remote" in cleaned_df.columns
        else "Unspecified"
    )
    cleaned_df["experience_tier"] = (  # Col U (21)
        cleaned_df["min_experience"].map(_experience_tier)
        if "min_experience" in cleaned_df.columns
        else "Unspecified"
    )
    cleaned_df["skills_count"] = parsed_skills.map(len)  # Col V (22)
    cleaned_df["skills_joined"] = parsed_skills.map(
        lambda lst: ", ".join(lst)
    )  # Col W (23)
    cleaned_df["posted_period"] = (  # Col X (24)
        cleaned_df["posted"].map(_extract_period)
        if "posted" in cleaned_df.columns
        else "Unknown"
    )
    cleaned_df["primary_location"] = parsed_locations.map(
        lambda lst: lst[0] if lst else "Unspecified"
    )  # Col Y (25)

    for col in cleaned_df.select_dtypes(include=["object", "string"]).columns:
        cleaned_df[col] = cleaned_df[col].map(_format_cell)

    # 3. Top Skills Table
    skill_counter = Counter()
    for skills in parsed_skills:
        for sk in set(skills):
            skill_counter[sk] += 1

    top_skills_df = pd.DataFrame(
        [
            {
                "Skill": skill,
                "Job Count": count,
                "% of Total Jobs": round((count / total_jobs) * 100, 2)
                if total_jobs
                else 0,
            }
            for skill, count in skill_counter.most_common(20)
        ]
    )

    top_fields = cleaned_df["field_clean"].value_counts().head(12).index.tolist()
    exp_tiers = ["Junior / 0-1 yrs", "Mid / 2-4 yrs", "Senior / 5+ yrs", "Unspecified"]

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        summary_ws = writer.book.create_sheet(title="Executive_Summary", index=0)
        top_skills_df.to_excel(writer, sheet_name="Top_Skills", index=False)
        cleaned_df.to_excel(writer, sheet_name="Cleaned_Jobs", index=False)
        profiling_df.to_excel(writer, sheet_name="Data_Profiling", index=False)

        n_rows = len(cleaned_df) + 1

        summary_ws["A1"] = "AI Job Matcher — Job Market Analytics"
        summary_ws["A1"].font = Font(size=15, bold=True, color="1F4E78")

        # KPI block (B3 = Total Jobs)
        kpis = [
            ("Total Jobs", f"=COUNTA(Cleaned_Jobs!A2:A{n_rows})", "#,##0"),
            ("Remote Jobs", f'=COUNTIF(Cleaned_Jobs!T2:T{n_rows},"Remote")', "#,##0"),
            ("Remote Share", "=B4/B3", "0.0%"),
            ("Avg Min Experience (Yrs)", f"=AVERAGE(Cleaned_Jobs!L2:L{n_rows})", "0.0"),
            ("Avg Skills per Job", f"=AVERAGE(Cleaned_Jobs!V2:V{n_rows})", "0.0"),
        ]
        for idx, (label, formula, num_fmt) in enumerate(kpis):
            r = 3 + idx
            summary_ws[f"A{r}"] = label
            summary_ws[f"A{r}"].font = Font(bold=True)
            summary_ws[f"B{r}"] = formula
            summary_ws[f"B{r}"].number_format = num_fmt

        # Table 1: Breakdown by Field (R = field_clean, T = work_mode, L = min_experience)
        t1_start = 10
        t1_headers = ["Field", "Jobs", "% Share", "Remote Jobs", "Avg Min Exp (Yrs)"]
        for col_i, h in enumerate(t1_headers, start=1):
            cell = summary_ws.cell(row=t1_start, column=col_i, value=h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="1F4E78")
            cell.alignment = Alignment(horizontal="center")

        for i, field_name in enumerate(top_fields):
            r = t1_start + 1 + i
            safe_name = field_name.replace('"', '""')
            summary_ws.cell(row=r, column=1, value=field_name)
            summary_ws.cell(
                row=r,
                column=2,
                value=f'=COUNTIF(Cleaned_Jobs!$R$2:$R${n_rows},"{safe_name}")',
            ).number_format = "#,##0"
            summary_ws.cell(row=r, column=3, value=f"=B{r}/$B$3").number_format = "0.0%"
            summary_ws.cell(
                row=r,
                column=4,
                value=f'=COUNTIFS(Cleaned_Jobs!$R$2:$R${n_rows},"{safe_name}",Cleaned_Jobs!$T$2:$T${n_rows},"Remote")',
            ).number_format = "#,##0"
            summary_ws.cell(
                row=r,
                column=5,
                value=f'=AVERAGEIFS(Cleaned_Jobs!$L$2:$L${n_rows},Cleaned_Jobs!$R$2:$R${n_rows},"{safe_name}")',
            ).number_format = "0.0"

        t1_end = t1_start + len(top_fields)

        # Table 2: Breakdown by Experience Tier (U = experience_tier, T = work_mode)
        t2_start = t1_end + 2
        t2_headers = ["Experience Tier", "Jobs", "% Share", "Remote Jobs"]
        for col_i, h in enumerate(t2_headers, start=1):
            cell = summary_ws.cell(row=t2_start, column=col_i, value=h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="2F5597")
            cell.alignment = Alignment(horizontal="center")

        for i, tier in enumerate(exp_tiers):
            r = t2_start + 1 + i
            summary_ws.cell(row=r, column=1, value=tier)
            summary_ws.cell(
                row=r,
                column=2,
                value=f'=COUNTIF(Cleaned_Jobs!$U$2:$U${n_rows},"{tier}")',
            ).number_format = "#,##0"
            summary_ws.cell(row=r, column=3, value=f"=B{r}/$B$3").number_format = "0.0%"
            summary_ws.cell(
                row=r,
                column=4,
                value=f'=COUNTIFS(Cleaned_Jobs!$U$2:$U${n_rows},"{tier}",Cleaned_Jobs!$T$2:$T${n_rows},"Remote")',
            ).number_format = "#,##0"

        # Chart 1: Jobs by Field
        chart1 = BarChart()
        chart1.type = "col"
        chart1.style = 10
        chart1.title = "Jobs by Field"
        chart1.y_axis.title = "Jobs"
        chart1.x_axis.title = "Field"
        chart1.add_data(
            Reference(summary_ws, min_col=2, min_row=t1_start, max_row=t1_end),
            titles_from_data=True,
        )
        chart1.set_categories(
            Reference(summary_ws, min_col=1, min_row=t1_start + 1, max_row=t1_end)
        )
        chart1.legend = None
        chart1.width = 16
        chart1.height = 10
        summary_ws.add_chart(chart1, "G3")

        # Chart 2: Top Skills on Top_Skills sheet
        if len(top_skills_df) > 0:
            skills_ws = writer.sheets["Top_Skills"]
            chart2 = BarChart()
            chart2.type = "bar"
            chart2.style = 11
            chart2.title = "Top 20 Required Skills"
            chart2.x_axis.title = "Jobs"
            chart2.add_data(
                Reference(
                    skills_ws, min_col=2, min_row=1, max_row=len(top_skills_df) + 1
                ),
                titles_from_data=True,
            )
            chart2.set_categories(
                Reference(
                    skills_ws, min_col=1, min_row=2, max_row=len(top_skills_df) + 1
                )
            )
            chart2.legend = None
            chart2.width = 16
            chart2.height = 12
            skills_ws.add_chart(chart2, "E2")

        for s_name in writer.sheets:
            ws = writer.sheets[s_name]
            if s_name != "Executive_Summary":
                ws.freeze_panes = "A2"
            for col_cells in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col_cells[:200])
                ws.column_dimensions[col_cells[0].column_letter].width = min(
                    max(max_len + 4, 14), 45
                )

    print(f"Portfolio Excel created: {output_path}")


if __name__ == "__main__":
    build_portfolio_excel()
