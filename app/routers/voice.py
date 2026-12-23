from fastapi import APIRouter, HTTPException, status

from app.schemas import VoiceParseRequest, VoiceParseResponse
from app.services.voice_parser import parse_voice_entry

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post("/parse", response_model=VoiceParseResponse)
def parse_voice(payload: VoiceParseRequest):
    result = parse_voice_entry(payload.text)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "Could not understand the entry. Please include a customer name, "
                "an amount, and a credit or payment keyword."
            ),
        )
    return result
