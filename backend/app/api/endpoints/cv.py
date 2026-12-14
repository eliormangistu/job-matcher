from fastapi import APIRouter, Depends, File, Request, Response, UploadFile
from sqlalchemy.orm import Session

from app.core import ErrorMessage, StatusCode, SuccessMessage
from app.core.security.csrf import require_csrf_token
from app.db.session import get_db
from app.middleware.rate_limit import is_ai_action_allowed
from app.repositories.job import get_all_for_matching
from app.schemas import BaseResponse, CVUploadData
from app.schemas.match import JobMatch
from app.schemas.responses.cv import CVResponse
from ..dependencies.auth import verify_access_token
from app.services.cv import create_cv, get_by_user_id, get_user_cv, process_cv
from app.services.cv_match import (
    get_job_matches_for_cv,
    refresh_matches_for_cv,
    save_matches,
)
from app.services.matching.matcher import rank_jobs

router = APIRouter(prefix="/cv", tags=["cv"])


@router.post(
    "/upload_cv",
    response_model=BaseResponse[CVUploadData],
)
async def upload_cv(
    http_request: Request,
    response: Response,
    file: UploadFile = File(...),
    user=Depends(verify_access_token),
    _: None = Depends(require_csrf_token),
    db: Session = Depends(get_db),
):
    if not is_ai_action_allowed(
        action="cv_upload",
        request=http_request,
        user_id=user.id,
    ):
        response.status_code = StatusCode.TOO_MANY_REQUESTS
        return BaseResponse(
            False,
            StatusCode.TOO_MANY_REQUESTS,
            ErrorMessage.TOO_MANY_REQUESTS,
            None,
        )

    profile = await process_cv(file)

    cv = create_cv(
        db=db,
        user_id=user.id,
        filename=file.filename,
        file_type=file.content_type or "application/pdf",
        content=None,
        profile=profile,
    )

    matches = rank_jobs(
        profile,
        get_all_for_matching(db),
    )

    save_matches(
        db=db,
        cv_id=cv.id,
        matches=matches,
    )

    return BaseResponse[CVUploadData](
        True,
        StatusCode.OK,
        SuccessMessage.CV_UPLOADED,
        CVUploadData(
            filename=file.filename,
            profile=profile,
            matches=matches,
        ),
    )


@router.get(
    "/get_cv",
    response_model=BaseResponse[CVResponse | None],
)
def get_cv(
    user=Depends(verify_access_token),
    db: Session = Depends(get_db),
):
    cv = get_by_user_id(
        db=db,
        user_id=user.id,
    )

    return BaseResponse[CVResponse | None](
        True,
        StatusCode.OK,
        SuccessMessage.CV_FETCHED,
        cv,
    )


@router.get(
    "/get_matches",
    response_model=BaseResponse[list[JobMatch]],
)
def get_matches(
    user=Depends(verify_access_token),
    db: Session = Depends(get_db),
):
    cv = get_user_cv(
        db=db,
        user_id=user.id,
    )

    if cv is None:
        return BaseResponse[list[JobMatch]](
            True,
            StatusCode.OK,
            SuccessMessage.CV_MATCHES_FETCHED,
            [],
        )

    matches = get_job_matches_for_cv(
        db=db,
        cv_id=cv.id,
    )

    return BaseResponse[list[JobMatch]](
        True,
        StatusCode.OK,
        SuccessMessage.CV_MATCHES_FETCHED,
        matches,
    )


@router.post(
    "/refresh_matches",
    response_model=BaseResponse[list[JobMatch]],
)
def refresh_matches(
    http_request: Request,
    response: Response,
    user=Depends(verify_access_token),
    _: None = Depends(require_csrf_token),
    db: Session = Depends(get_db),
):
    if not is_ai_action_allowed(
        action="cv_refresh",
        request=http_request,
        user_id=user.id,
    ):
        response.status_code = StatusCode.TOO_MANY_REQUESTS
        return BaseResponse(
            False,
            StatusCode.TOO_MANY_REQUESTS,
            ErrorMessage.TOO_MANY_REQUESTS,
            None,
        )

    cv = get_user_cv(
        db=db,
        user_id=user.id,
    )

    if cv is None:
        return BaseResponse[list[JobMatch]](
            True,
            StatusCode.OK,
            SuccessMessage.CV_MATCHES_FETCHED,
            [],
        )

    refresh_matches_for_cv(
        db=db,
        cv_id=cv.id,
    )

    matches = get_job_matches_for_cv(
        db=db,
        cv_id=cv.id,
    )

    return BaseResponse[list[JobMatch]](
        True,
        StatusCode.OK,
        SuccessMessage.CV_MATCHES_FETCHED,
        matches,
    )
