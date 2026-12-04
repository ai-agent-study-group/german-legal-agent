"""
질문에 대한 답변을 만드는곳.
router는 HTTP( 주소, 토큰, 상태 코드만) 맡고, 실제 답변을 만드는 일은 여기서 진행.
답변은 law_project/agent 의 agent가 만든다.
"""

import logging

import groq
from langgraph.errors import GraphRecursionError

from law_project.agent.graph import MissingApiKeyError, build_graph, make_llm
from law_project.core.config import get_settings
from law_project.schemas.chat import ChatResponse, Turn

logger = logging.getLogger(__name__)

UNSUPPORTED_DOMAIN_ANSWER = "지금은 주거·임대 분야만 안내할 수 있습니다."
LIMIT_ANSWER = "검색을 여러 번 했지만 답을 만들지 못했습니다. 질문을 바꿔서 다시 시도해 주세요."


class AnswerUnavailableError(Exception):
    """모델이나 자료 저장소를 쓸 수 없어 답을 만들지 못함. router가 503으로 바꾼다."""


def create_answer(domain:str, messages:list[Turn]) -> ChatResponse:
    """
    도메인과 대화기록을 받아 답변과 출처를 돌려줌.
    citations, activities는 아직 채우지 않는다 (빈 목록).
    """
    # 자료와 지시문이 임대차 전용이다. 다른 분야는 모델을 부르지 않고 바로 답한다 (비용 없음).
    if domain != "housing":
        return ChatResponse(answer=UNSUPPORTED_DOMAIN_ANSWER)

    history = [(m.role, m.content) for m in messages]  # [("user", "..."), ("assistant", "..."), ...]
    try:
        graph = build_graph(domain, make_llm(get_settings()))
        result = graph.invoke({"messages": history})
    except GraphRecursionError:  # 모델 호출 상한에 닿음. 서버 오류가 아니므로 안내 문구로 답한다
        return ChatResponse(answer=LIMIT_ANSWER)
    # MissingApiKeyError: 키 없음. GroqError: 한도 초과, 연결 실패, 시간 초과 등. OSError: 자료 파일을 못 읽음.
    except (MissingApiKeyError, groq.GroqError, OSError) as error:
        logger.exception("답변 생성 실패")  # 원인은 서버 로그에만 남기고 사용자에게는 보여 주지 않는다
        raise AnswerUnavailableError from error

    return ChatResponse(answer=result["messages"][-1].content)  # 마지막 메시지 = 모델의 최종 답
