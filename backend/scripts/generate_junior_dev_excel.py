import json
import os
import re
import pandas as pd
from sqlalchemy import create_engine, inspect

try:
    from app.core.config import DATABASE_URL
except ImportError:
    DATABASE_URL = os.getenv("DATABASE_URL")


JUNIOR_INCLUDE_PATTERNS = [
    r"\bjunior\b",
    r"\bjr\.?\b",
    r"\bentry[\s_-]?level\b",
    r"\bgraduate\b",
    r"\bassociate\b",
    r"\bsoftware\s+(developer|engineer)\b",
    r"\b(frontend|front-end|backend|back-end|fullstack|full-stack)\s+(developer|engineer)\b",
    r"\b(web|mobile|python|java|javascript|typescript|react|node)\s+(developer|engineer)\b",
]

SENIOR_EXCLUDE_PATTERNS = [
    r"\bsenior\b",
    r"\bsr\.?\b",
    r"\blead\b",
    r"\bstaff\b",
    r"\bprincipal\b",
    r"\barchitect\b",
    r"\bvp\b",
    r"\bhead of\b",
    r"\bmanager\b",
    r"\bintern\b",
    r"\binternship\b",
]

MAX_JUNIOR_EXPERIENCE_YEARS = 2.0


def _format_for_excel(val):
    if isinstance(val, list):
        return ", ".join(str(x).strip() for x in val if str(x).strip())
    if isinstance(val, dict):
        return json.dumps(val, ensure_ascii=False, default=str)
    return val


def _parse_min_experience(val) -> float | None:
    if val is None or (isinstance(val, float) and pd.isna(val)) or val == "":
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        match = re.search(r"(\d+(?:\.\d+)?)", str(val))
        return float(match.group(1)) if match else None


def _is_junior_dev_row(row: pd.Series) -> bool:
    title = str(row.get("title") or row.get("job_title") or "").strip().lower()
    field = str(row.get("field") or "").strip().lower()
    description = str(row.get("description") or "").strip().lower()
    combined = f"{title} {field}"

    if any(re.search(pat, title) for pat in SENIOR_EXCLUDE_PATTERNS):
        return False

    has_signal = any(
        re.search(pat, combined) for pat in JUNIOR_INCLUDE_PATTERNS
    ) or any(
        re.search(pat, description[:400])
        for pat in [
            r"\bjunior\b",
            r"\bentry[\s_-]?level\b",
            r"\b0-2\s+years\b",
            r"\bup to 2 years\b",
        ]
    )

    if not has_signal:
        return False

    exp_raw = (
        row.get("min_experience")
        if "min_experience" in row and pd.notna(row.get("min_experience"))
        else row.get("years_of_experience")
    )
    min_exp = _parse_min_experience(exp_raw)
    if min_exp is not None and min_exp > MAX_JUNIOR_EXPERIENCE_YEARS:
        return False

    return True


def export_junior_dev_jobs_to_excel(
    table_name: str = "jobs",
    output_path: str = "reports/analytics/junior_dev_jobs.xlsx",
):
    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL not found. Set it in app/core/config.py or environment variables."
        )

    engine = create_engine(DATABASE_URL)

    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print("Available tables in DB:", tables)

    if table_name not in tables:
        raise ValueError(f"Table '{table_name}' not found. Choose one from: {tables}")

    df = pd.read_sql(f"SELECT * FROM {table_name}", engine)

    for col in df.columns:
        if isinstance(df[col].dtype, pd.DatetimeTZDtype):
            df[col] = df[col].dt.tz_localize(None)

    junior_df = df[df.apply(_is_junior_dev_row, axis=1)].copy()
    print(f"\nFound {len(junior_df)} junior dev roles out of {len(df)} total rows.")

    preferred_order = [
        "id",
        "title",
        "company",
        "location",
        "remote",
        "field",
        "min_experience",
        "required_skills",
        "url",
        "source",
        "description",
    ]
    ordered_cols = [c for c in preferred_order if c in junior_df.columns] + [
        c for c in junior_df.columns if c not in preferred_order
    ]
    junior_df = junior_df[ordered_cols]

    # הוספת עמודות עבודה לשליחת קורות חיים
    junior_df["cv_sent"] = "No"
    junior_df["notes"] = ""

    excel_df = junior_df.copy()
    for col in excel_df.select_dtypes(include=["object"]).columns:
        excel_df[col] = excel_df[col].map(_format_for_excel)

    summary_df = pd.DataFrame(
        {
            "Metric": [
                "Total Rows in Table",
                "Filtered Junior Dev Roles",
                "Max Min-Experience Included (Yrs)",
            ],
            "Value": [
                len(df),
                len(junior_df),
                MAX_JUNIOR_EXPERIENCE_YEARS,
            ],
        }
    )

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        excel_df.to_excel(writer, sheet_name="Junior_Dev_Jobs", index=False)

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"
            for col_cells in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col_cells)
                ws.column_dimensions[col_cells[0].column_letter].width = min(
                    max_len + 4, 50
                )

    print(f"\nExcel report generated successfully: {output_path}")


if __name__ == "__main__":
    export_junior_dev_jobs_to_excel(table_name="jobs")
