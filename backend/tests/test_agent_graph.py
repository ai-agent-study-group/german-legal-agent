"""agent 그래프 테스트. 가짜 모델을 써서 AI를 호출하지 않는다 (비용 없음, 결과가 항상 같음)."""

import pytest
from langchain_core.messages import AIMessage
from langgraph.errors import GraphRecursionError

from law_project.agent.graph import build_graph, make_llm
from law_project.core.config import Settings, get_settings
from law_project.search.loader import DATA_FILES

needs_data = pytest.mark.skipif(
    not all((get_settings().data_dir / name).exists() for name in DATA_FILES),
    reason="수집 데이터 JSON이 없음",
)


class FakeLLM:
    """정해 둔 응답을 순서대로 돌려주는 가짜 모델."""

    def __init__(self, replies):
        self.replies = iter(replies)
        self.received = []  # 모델이 받은 입력을 호출마다 기록

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.received.append(messages)
        return next(self.replies)


def search_request(call_id):
    call = {"name": "search_sources", "args": {"query": "Kaution"}, "id": call_id}
    return AIMessage(content="", tool_calls=[call])


@needs_data
def test_tool_result_goes_back_to_model():
    llm = FakeLLM([search_request("1"), AIMessage(content="최종 답변")])
    result = build_graph("housing", llm).invoke({"messages": [("user", "보증금 질문")]})

    assert result["messages"][-1].content == "최종 답변"
    assert len(llm.received) == 2
    tool_message = llm.received[1][-1]  # 두 번째 호출에서 모델이 마지막으로 받은 것
    assert tool_message.type == "tool"
    assert "BGB § 551" in tool_message.content


@needs_data
def test_model_calls_are_capped_at_five():
    llm = FakeLLM(search_request(str(n)) for n in range(100))  # 도구만 계속 요청하는 모델
    with pytest.raises(GraphRecursionError):
        build_graph("housing", llm).invoke({"messages": [("user", "질문")]})
    assert len(llm.received) == 5


def test_make_llm_without_key_fails():
    with pytest.raises(RuntimeError):
        make_llm(Settings(groq_api_key=None))
