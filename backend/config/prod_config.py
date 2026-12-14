import os

#MAIN
APP_TITLE = os.getenv("APP_TITLE", "JOB MATCHER")

# DATABASE

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")

DATABASE_URL = os.getenv("DATABASE_URL")

# REDIS

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

REDIS_URL = os.getenv("REDIS_URL")

# TRUSTED PROXIES

TRUSTED_PROXY_IPS = [
    ip.strip() for ip in os.getenv("TRUSTED_PROXY_IPS", "").split(",") if ip.strip()
]

# RATE LIMIT

RATE_LIMIT = 100
RATE_LIMIT_WINDOW_SECONDS = 60
AI_ACTION_LIMIT = int(os.getenv("AI_ACTION_LIMIT", "5"))
AI_ACTION_WINDOW_SECONDS = int(os.getenv("AI_ACTION_WINDOW_SECONDS", "3600"))

# CACHE

JOBS_CACHE_TTL = 900

# AI

GEMINI_MODELS = [
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-3.5-flash-lite",
]
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# OAUTH

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")


# AIRTABLE

JOB_LOOKBACK_DAYS = 90
MAX_JOB_EXPERIENCE = 5
ALLOWED_JOB_FIELDS = [
    "Software Engineering",
    "Data Science, ML & Algorithms",
    "DevOps",
    "Data Engineering",
    "Frontend Development",
    "Mobile Development",
    "Embedded, Low Level & Firmware Engineering",
]

# JOB
SKILL_WEIGHT = 50
EXPERIENCE_WEIGHT = 20
ROLE_WEIGHT = 15
LANGUAGE_WEIGHT = 10
EDUCATION_WEIGHT = 5

# CORS
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

# AIRTABLE
AIRTABLE_VIEW_URL = (
    "https://airtable.com/embed/"
    "appwewqLk7iUY4azc/"
    "shrQBuWjXd0YgPqV6"
    "?backgroundColor=cyan&viewControls=on"
)

# CONTENT
SPACE_ID = os.getenv("SPACE_ID", "")
ENTRY_ID = os.getenv("ENTRY_ID", "")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")

# CONTENT CACHE
CONTENT_CACHE_TTL_SECONDS = int(os.getenv("CONTENT_CACHE_TTL_SECONDS", "3600"))
CONTENTFUL_WEBHOOK_SECRET = os.getenv("CONTENTFUL_WEBHOOK_SECRET", "")

# JWT
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")
if not JWT_SECRET_KEY.strip():
    raise RuntimeError("JWT_SECRET_KEY must be configured in production")

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))
JWT_ISSUER = os.getenv(
    "JWT_ISSUER",
    "job-matcher",
)

# COOCKIES
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true").lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax")
COOKIE_MAX_AGE = int(
    os.getenv(
        "COOKIE_MAX_AGE",
        "3600",
    )
)

# FILE
MAX_CV_FILE_SIZE = int(os.getenv("MAX_CV_FILE_SIZE", str(5 * 1024 * 1024)))

ALLOWED_CV_EXTENSIONS = {
    extension.strip().lower()
    for extension in os.getenv(
        "ALLOWED_CV_EXTENSIONS",
        ".pdf",
    ).split(",")
    if extension.strip()
}

ALLOWED_CV_CONTENT_TYPES = {
    content_type.strip().lower()
    for content_type in os.getenv(
        "ALLOWED_CV_CONTENT_TYPES",
        "application/pdf",
    ).split(",")
    if content_type.strip()
}


# HTTPS
HSTS_ENABLED = (
    os.getenv(
        "HSTS_ENABLED",
        "false",
    ).lower()
    == "true"
)

HSTS_MAX_AGE = int(
    os.getenv(
        "HSTS_MAX_AGE",
        "31536000",
    )
)

# ANALYTICS
ANALYTICS_EXPERIENCE_TIERS = [
    ("Junior (0-1 yrs)", 0.0, 1.0),
    ("Mid (2-4 yrs)", 1.0, 4.0),
    ("Senior (5+ yrs)", 4.0, None),
]
ANALYTICS_UNSPECIFIED_TIER = "Unspecified"

ANALYTICS_TOP_FIELDS_LIMIT = 10
ANALYTICS_TOP_SKILLS_LIMIT = 12
ANALYTICS_TOP_MISSING_SKILLS_LIMIT = 10

ANALYTICS_HIGH_MATCH_THRESHOLD_UNIT = 0.75
ANALYTICS_HIGH_MATCH_THRESHOLD_PERCENT = 75.0
ANALYTICS_CACHE_TTL_SECONDS = int(os.getenv("ANALYTICS_CACHE_TTL_SECONDS", "900"))

# RESEND
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
RESEND_FROM_EMAIL = os.getenv(
    "RESEND_FROM_EMAIL",
    "onboarding@resend.dev",
)

# FRONTEND
FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "https://job-matcher-tau.vercel.app",
)

# CLOUDINARY_URL
CLOUDINARY_URL = os.getenv("CLOUDINARY_URL")
CLOUDINARY_AVATAR_UPLOAD_PRESET = os.getenv("CLOUDINARY_AVATAR_UPLOAD_PRESET")
CLOUDINARY_AVATAR_FOLDER = os.getenv(
    "CLOUDINARY_AVATAR_FOLDER",
    "job-matcher/avatars",
)

# AVATAR

MAX_AVATAR_FILE_SIZE = int(os.getenv("MAX_AVATAR_FILE_SIZE", str(5 * 1024 * 1024)))

ALLOWED_AVATAR_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}

ALLOWED_AVATAR_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}

#HIBP
HIBP_URL=os.getenv("HIBP_URL","https://api.pwnedpasswords.com/range/")