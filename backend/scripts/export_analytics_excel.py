import json
import os
import pandas as pd
from sqlalchemy import create_engine, inspect

try:
    from app.core.config import DATABASE_URL
except ImportError:
    DATABASE_URL = os.getenv("DATABASE_URL")


def _make_hashable_for_nunique(series: pd.Series) -> int:
    def _norm(val):
        if isinstance(val, list):
            return tuple(_norm(x) for x in val)
        if isinstance(val, dict):
            return json.dumps(val, sort_keys=True, default=str)
        return val

    return series.map(_norm).nunique(dropna=True)


def _format_for_excel(val):
    if isinstance(val, (list, dict)):
        return json.dumps(val, ensure_ascii=False, default=str)
    return val


def export_jobs_to_excel(
    table_name: str = "jobs",
    output_path: str = "reports/analytics/jobs_analytics_report.xlsx",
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

    print(f"\nLoaded {len(df)} rows and {len(df.columns)} columns.")

    profiling_df = pd.DataFrame(
        {
            "Column Name": df.columns,
            "Data Type": [str(t) for t in df.dtypes],
            "Total Rows": len(df),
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
            "Unique Values": [_make_hashable_for_nunique(df[c]) for c in df.columns],
            "Sample Value": [
                _format_for_excel(df[c].dropna().iloc[0])
                if df[c].dropna().shape[0] > 0
                else "NULL"
                for c in df.columns
            ],
        }
    )
    profiling_df["Null %"] = (profiling_df["Null Count"] / len(df) * 100).round(2)
    profiling_df["Sample Value"] = (
        profiling_df["Sample Value"].astype(str).str.slice(0, 100)
    )

    excel_df = df.copy()
    for col in excel_df.select_dtypes(include=["object"]).columns:
        excel_df[col] = excel_df[col].map(_format_for_excel)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        profiling_df.to_excel(writer, sheet_name="Data_Profiling", index=False)
        excel_df.to_excel(writer, sheet_name="Raw_Jobs_Data", index=False)

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"
            for col_cells in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col_cells)
                ws.column_dimensions[col_cells[0].column_letter].width = min(
                    max_len + 4, 45
                )

    print(f"\nExcel report generated successfully: {output_path}")


if __name__ == "__main__":
    export_jobs_to_excel(table_name="jobs")
