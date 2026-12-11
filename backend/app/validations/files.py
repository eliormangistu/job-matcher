from pathlib import Path
from fastapi import UploadFile
from app.core.exceptions import InvalidFileException
from app.core.config import (
    MAX_CV_FILE_SIZE,
    ALLOWED_CV_EXTENSIONS,
    ALLOWED_CV_CONTENT_TYPES,
    ALLOWED_AVATAR_CONTENT_TYPES,
    ALLOWED_AVATAR_EXTENSIONS,
    MAX_AVATAR_FILE_SIZE,
)


def validate_cv_filename(
    filename: str | None,
) -> None:
    if not filename:
        raise InvalidFileException()

    path = Path(filename)

    if path.name != filename:
        raise InvalidFileException()

    if path.suffix.lower() not in ALLOWED_CV_EXTENSIONS:
        raise InvalidFileException()


async def validate_cv_file_size(
    file: UploadFile,
) -> None:
    total_size = 0

    while chunk := await file.read(1024 * 1024):
        total_size += len(chunk)

        if total_size > MAX_CV_FILE_SIZE:
            await file.seek(0)
            raise InvalidFileException()

    await file.seek(0)


async def validate_pdf_signature(
    file: UploadFile,
) -> None:
    header = await file.read(5)

    await file.seek(0)

    if header != b"%PDF-":
        raise InvalidFileException()


def validate_cv_content_type(
    content_type: str | None,
) -> None:
    if not content_type:
        raise InvalidFileException()

    if content_type.lower() not in ALLOWED_CV_CONTENT_TYPES:
        raise InvalidFileException()


def validate_avatar_filename(filename: str | None) -> None:
    if not filename:
        raise InvalidFileException()

    path = Path(filename)

    if path.name != filename:
        raise InvalidFileException()

    if path.suffix.lower() not in ALLOWED_AVATAR_EXTENSIONS:
        raise InvalidFileException()


def validate_avatar_content_type(content_type: str | None) -> None:
    if not content_type:
        raise InvalidFileException()

    if content_type.lower() not in ALLOWED_AVATAR_CONTENT_TYPES:
        raise InvalidFileException()


async def validate_avatar_file(file: UploadFile) -> None:
    total_size = 0
    header = await file.read(12)

    if not (
        header.startswith(b"\xff\xd8\xff")
        or header.startswith(b"\x89PNG\r\n\x1a\n")
        or (header.startswith(b"RIFF") and header[8:12] == b"WEBP")
    ):
        await file.seek(0)
        raise InvalidFileException()

    await file.seek(0)

    while chunk := await file.read(1024 * 1024):
        total_size += len(chunk)

        if total_size > MAX_AVATAR_FILE_SIZE:
            await file.seek(0)
            raise InvalidFileException()

    await file.seek(0)
