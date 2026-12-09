from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core import StatusCode, SuccessMessage
from app.core.logger import ServiceLogger
from app.core.security.cookies import get_access_token_cookie
from app.core.security.token.jwt import decode_access_token
from app.db.session import get_db
from app.schemas import BaseResponse
from app.schemas.responses.analytics import MarketInsightsResponse
from app.services.analytics.analytics import build_market_insights
from app.services.user import get_current_user

logger = ServiceLogger("analytics")

router = APIRouter(
    prefix="/analytics",
    tags=["analytics"],
)


@router.get(
    "/market_insights",
    response_model=BaseResponse[MarketInsightsResponse],
)
def get_market_insights(
    field: Optional[str] = Query(default=None),
    remote_only: bool = Query(default=False),
    access_token: Optional[str] = Depends(get_access_token_cookie),
    db: Session = Depends(get_db),
) -> BaseResponse[MarketInsightsResponse]:
    user_id = decode_access_token(access_token) if access_token else None
    user = get_current_user(db=db, user_id=user_id) if user_id is not None else None
    resolved_user_id = user.id if user else None

    insights = build_market_insights(
        db=db,
        field=field,
        remote_only=remote_only,
        user_id=resolved_user_id,
    )

    logger.info(
        "Served market insights",
        action="get_market_insights",
        user_id=resolved_user_id,
    )

    return BaseResponse(
        success=True,
        status_code=StatusCode.OK,
        message=SuccessMessage.ANALYTICS,
        data=insights,
    )
