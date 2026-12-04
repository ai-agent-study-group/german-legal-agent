"""
질문에 대한 답변을 만드는곳.
router는 HTTP( 주소, 토큰, 상태 코드만) 맡고, 실제 답변을 만드는 일은 여기서 진행.
답변은 law_project/agent 의 agent가 만든다.
"""

import logging

import groq
from langgraph.errors import GraphRecursionError

from law_project.agent.grounding import unsupported_sections
from law_project.agent.graph import MissingApiKeyError, build_graph, make_llm
from law_project.agent.report import activities_from, citations_from
from law_project.core.config import get_settings
from law_project.schemas.chat import Activity, ChatResponse, Turn

logger = logging.getLogger(__name__)

UNSUPPORTED_DOMAIN_ANSWER = "지금은 주거·임대 분야만 안내할 수 있습니다."
UNSUPPORTED_WARNING = (
    "\n\n> ⚠️ 이 답변의 {sections}은(는) 검색한 자료에서 확인되지 않았습니다. "
    "해당 부분은 근거가 없을 수 있으니 참고하지 마세요."
)
LIMIT_ANSWER = "검색을 여러 번 했지만 답을 만들지 못했습니다. 질문을 바꿔서 다시 시도해 주세요."


class AnswerUnavailableError(Exception):
    """모델이나 자료 저장소를 쓸 수 없어 답을 만들지 못함. router가 503으로 바꾼다."""


def create_answer(domain:str, messages:list[Turn]) -> ChatResponse:
    """
    도메인과 대화기록을 받아 답변과 출처를 돌려줌.
    출처와 활동 기록은 모델이 실제로 요청한 도구 호출에서 만든다 (agent/report.py).
    """
    # 자료와 지시문이 임대차 전용이다. 다른 분야는 모델을 부르지 않고 바로 답한다 (비용 없음).
    if domain != "housing":
        return ChatResponse(answer=UNSUPPORTED_DOMAIN_ANSWER)

    history = [(m.role, m.content) for m in messages]  # [("user", "..."), ("assistant", "..."), ...]
    produced = []  # agent가 만든 메시지. 상한에 걸려 중단돼도 그때까지의 기록이 남는다
    try:
        graph = build_graph(domain, make_llm(get_settings()))
        # stream: 노드(모델, 도구)가 하나 끝날 때마다 그 결과를 받는다. invoke는 다 끝나야 결과를 준다.
        for update in graph.stream({"messages": history}, stream_mode="updates"):
            for node_output in update.values():
                produced.extend(node_output["messages"])
    except GraphRecursionError:  # 모델 호출 상한에 닿음. 서버 오류가 아니므로 안내 문구로 답한다
        activities = activities_from(produced)
        activities.append(Activity(type="limit", label="호출 한도 도달", detail="검색·읽기를 멈췄습니다"))
        return ChatResponse(answer=LIMIT_ANSWER, activities=activities)
    # MissingApiKeyError: 키 없음. GroqError: 한도 초과, 연결 실패, 시간 초과 등. OSError: 자료 파일을 못 읽음.
    except (MissingApiKeyError, groq.GroqError, OSError) as error:
        logger.exception("답변 생성 실패")  # 원인은 서버 로그에만 남기고 사용자에게는 보여 주지 않는다
        raise AnswerUnavailableError from error

    answer = produced[-1].content  # 마지막 메시지 = 모델의 최종 답
    activities = activities_from(produced)
    activities.append(Activity(type="answer", label="답변 작성"))

    # 근거 검사: 답에 나온 조문 번호가 도구 결과(type "tool")에 있었는지 본다. 없으면 답 끝에 경고를 붙인다.
    source_texts = [m.content for m in produced if m.type == "tool"]
    unsupported = unsupported_sections(answer, source_texts)
    if unsupported:
        sections = ", ".join(f"§ {number}" for number in unsupported)
        answer += UNSUPPORTED_WARNING.format(sections=sections)
        activities.append(Activity(type="error", label="근거 확인 필요", detail=sections))
        logger.warning("자료에 없는 조문 번호: %s", sections)

    return ChatResponse(
        answer=answer,
        citations=citations_from(produced, domain),
        activities=activities,
    )
