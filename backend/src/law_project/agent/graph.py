"""agent 그래프: 모델 노드 + 도구 노드 + 조건부 간선.

    START -> model --(도구 요청 있음)--> tools -> model ...
                  \\--(도구 요청 없음)--> END
"""

from typing import Annotated

import httpx
from langchain_groq import ChatGroq
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

from law_project.agent.prompts import SYSTEM_PROMPT
from law_project.agent.tools import make_tools
from law_project.core.config import Settings

MODEL = "openai/gpt-oss-120b"
TIMEOUT_SECONDS = 30
RECURSION_LIMIT = 10  # 노드 실행 횟수 상한. 질문 1개당 모델 호출은 최대 5번이다 (비용 상한)


class State(TypedDict):
    # 대화 기록. add_messages: 노드가 돌려준 메시지를 덮어쓰지 않고 뒤에 이어 붙인다.
    messages: Annotated[list, add_messages]


class MissingApiKeyError(RuntimeError):
    """GROQ_API_KEY가 없거나 비어 있음."""


def make_llm(settings: Settings) -> ChatGroq:
    """설정의 API 키로 모델 객체를 만든다. 이 함수만으로는 모델을 호출하지 않는다."""
    if not settings.groq_api_key:  # 없음(None)과 빈 값("GROQ_API_KEY=")을 모두 거른다
        raise MissingApiKeyError("GROQ_API_KEY가 설정되지 않았습니다.")
    options = {}
    if settings.llm_force_ipv4:
        transport = httpx.HTTPTransport(local_address="0.0.0.0")  # IPv4로만 접속
        options["http_client"] = httpx.Client(transport=transport, timeout=TIMEOUT_SECONDS)
    # temperature=0: 답의 흔들림을 줄인다 (완전히 없애지는 못한다).
    # max_retries=1, timeout: 몰래 여러 번 다시 호출하거나 오래 기다리지 않게 한다.
    return ChatGroq(
        model=MODEL,
        api_key=settings.groq_api_key,
        temperature=0,
        max_retries=1,
        timeout=TIMEOUT_SECONDS,
        **options,
    )


def build_graph(domain: str, llm):
    """분야(domain)와 모델(llm)을 받아 agent 그래프를 만든다.

    모델을 밖에서 받는 이유: 테스트에서 가짜 모델을 넣어 비용 없이 흐름을 확인하기 위해서다.
    """
    tools = make_tools(domain)
    llm_with_tools = llm.bind_tools(tools)  # 모델에게 "이런 도구가 있다"고 알려 준다

    def call_model(state: State):
        # 모델은 이전 호출을 기억하지 않는다. 지시문과 지금까지의 대화를 매번 전부 보낸다.
        # Groq 프롬프트 캐싱(자동): 앞부분이 이전 요청과 글자까지 같으면 재사용될 수 있다 (보장되지 않음).
        # 그래서 지시문에 날짜·사용자 정보처럼 바뀌는 값을 넣지 않는다. 바뀌는 내용은 뒤(messages)에 붙인다.
        # 확인: 응답의 usage_metadata["input_token_details"]["cache_read"]
        response = llm_with_tools.invoke([("system", SYSTEM_PROMPT)] + state["messages"])
        return {"messages": [response]}

    builder = StateGraph(State)
    builder.add_node("model", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "model")
    builder.add_conditional_edges("model", tools_condition)  # 도구 요청이 있으면 tools, 없으면 끝
    builder.add_edge("tools", "model")
    # 상한을 그래프에 붙여 둔다. 부르는 쪽이 빠뜨려도 적용된다. 넘으면 GraphRecursionError가 난다.
    return builder.compile().with_config(recursion_limit=RECURSION_LIMIT)
