from google.genai import types

from app.integrations.gemini.client import gemini_generate_content
from app.core.logger import ServiceLogger
from app.schemas.cv import CvCandidateProfile
from app.services.prompts.cv import CV_ANALYSIS_PROMPT


logger = ServiceLogger("gemini")


def analyze_cv_with_gemini(
    pdf_data: bytes,
) -> CvCandidateProfile:
    logger.info(
        "Sending CV to Gemini",
        action="gemini_request",
    )

    response = gemini_generate_content(
        contents=[
            types.Part.from_bytes(
                data=pdf_data,
                mime_type="application/pdf",
            ),
            CV_ANALYSIS_PROMPT,
        ],
        response_schema=CvCandidateProfile,
    )

    logger.info(
        "Gemini CV analysis completed",
        action="gemini_request",
    )

    return CvCandidateProfile.model_validate_json(
        response.text,
    )