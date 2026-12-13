from urllib.parse import urlparse, unquote

import cloudinary

from app.core.config import CLOUDINARY_URL
from app.core.logger import ServiceLogger


logger = ServiceLogger("cloudinary")

if not CLOUDINARY_URL:
    raise RuntimeError("CLOUDINARY_URL is not configured")

parsed_url = urlparse(CLOUDINARY_URL)

if parsed_url.scheme != "cloudinary":
    raise ValueError("Invalid CLOUDINARY_URL scheme")

if not all([parsed_url.username, parsed_url.password, parsed_url.hostname]):
    raise ValueError("Invalid CLOUDINARY_URL format")

cloudinary.config(
    cloud_name=parsed_url.hostname,
    api_key=unquote(parsed_url.username),
    api_secret=unquote(parsed_url.password),
    secure=True,
)


def get_cloudinary():
    return cloudinary


def get_cloudinary_cloud_name() -> str:
    cloud_name = cloudinary.config().cloud_name

    if not cloud_name:
        raise RuntimeError("Cloudinary cloud name is not configured")

    return cloud_name
