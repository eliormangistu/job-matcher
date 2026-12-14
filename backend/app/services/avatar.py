import re
from fastapi import UploadFile
from cloudinary import uploader
from urllib.parse import urlparse, unquote
from app.core.config import (
    CLOUDINARY_AVATAR_UPLOAD_PRESET,
    CLOUDINARY_AVATAR_FOLDER,
)
from app.integrations.cloudinary.client import (
    get_cloudinary,
    get_cloudinary_cloud_name,
)
from app.core.logger import ServiceLogger

logger = ServiceLogger("avatar")


def upload_avatar(file: UploadFile) -> dict:
    logger.info(
        "Uploading avatar",
        action="upload_avatar",
    )

    if not CLOUDINARY_AVATAR_UPLOAD_PRESET:
        raise RuntimeError("Cloudinary avatar upload preset is not configured")

    get_cloudinary()

    result = uploader.upload(
        file.file,
        upload_preset=CLOUDINARY_AVATAR_UPLOAD_PRESET,
        resource_type="image",
        transformation=[
            {
                "width": 500,
                "height": 500,
                "crop": "fill",
                "gravity": "auto",
            }
        ],
    )

    logger.info(
        "Avatar uploaded",
        action="upload_avatar",
    )

    return {
        "url": result["secure_url"],
        "public_id": result["public_id"],
    }


def delete_avatar(public_id: str) -> None:
    logger.info(
        "Deleting avatar",
        action="delete_avatar",
    )

    cloudinary = get_cloudinary()

    result = cloudinary.uploader.destroy(
        public_id,
        resource_type="image",
        invalidate=True,
    )

    logger.info(
        "Avatar deletion completed",
        action="delete_avatar",
        result=result.get("result"),
    )


def extract_avatar_public_id(url: str | None) -> str | None:
    if not CLOUDINARY_AVATAR_FOLDER:
        raise RuntimeError("Cloudinary avatar folder is not configured")

    parsed = urlparse(url)

    if parsed.scheme != "https":
        return None

    if parsed.netloc != "res.cloudinary.com":
        return None

    parts = parsed.path.strip("/").split("/")

    if len(parts) < 5:
        return None

    if parts[0] != get_cloudinary_cloud_name():
        return None

    if parts[1:3] != ["image", "upload"]:
        return None

    version_index = next(
        (
            index
            for index, part in enumerate(parts[3:], start=3)
            if re.fullmatch(r"v\d+", part)
        ),
        None,
    )

    if version_index is None:
        return None

    public_id_parts = parts[version_index + 1 :]

    if not public_id_parts:
        return None

    public_id = unquote("/".join(public_id_parts))
    public_id = public_id.rsplit(".", 1)[0]

    expected_folder = CLOUDINARY_AVATAR_FOLDER.strip("/")

    if not public_id.startswith(f"{expected_folder}/"):
        return None

    return public_id
