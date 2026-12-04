from fastapi import APIRouter, Depends, HTTPException, status

from law_project.core.security import require_token
from law_project.schemas.chat import ChatRequest, ChatResponse
from law_project.schemas.common import SERVICE_UNAVAILABLE, UNAUTHORIZED
from law_project.services.chat import AnswerUnavailableError, create_answer

# APIRouter는 FastAPI에서 API를 묶어서 관리할 수 있는 도구.
# ChatRequest, ChatResponse는 schemas.chat 모듈에서 정의한 요청과 응답의 모양을 정의.

# API 묶음 (router) 생성.
router = APIRouter(
    prefix="/v1",
    tags=["chat"],
    dependencies=[Depends(require_token)],
    responses=UNAUTHORIZED,
)

# API 하나 등록
@router.post(
    "/chat",
    summary="법률 정보 질문하기",
    response_model=ChatResponse,
    responses=SERVICE_UNAVAILABLE,
)

def chat(request: ChatRequest) -> ChatResponse:
    """분야와 대화 기록을 service에 넘기고, 받은 답을 그대로 돌려준다."""
    try:
        return create_answer(request.domain, request.messages)
    except AnswerUnavailableError:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "자료 또는 제공자 설정을 확인해주세요.")