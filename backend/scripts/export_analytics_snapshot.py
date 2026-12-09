import pandas as pd
from sqlalchemy import create_engine
from app.core.config import DATABASE_URL  # או משתנה הסביבה שלך לחיבור ל-DB

engine = create_engine(DATABASE_URL)

# החליפי את 'jobs' בשם הטבלה האמיתי שלך ב-PostgreSQL
df = pd.read_sql("SELECT * FROM jobs", engine)

print("Shape:", df.shape)
print("\nColumns & Nulls:")
print(df.isnull().sum())
print("\nSample rows:")
print(df.head(3).T)

df.to_csv("reports/analytics/jobs_raw_snapshot.csv", index=False, encoding="utf-8-sig")
print("\nSaved to reports/analytics/jobs_raw_snapshot.csv")
