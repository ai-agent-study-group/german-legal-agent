"""모든 테스트에 적용되는 준비. API 요청 테스트가 실제 AI를 호출하지 않게 한다 (비용 방지)."""

import pytest
from langchain_core.messages import AIMessage


class FakeChatLLM:
    """가짜 모델. replies에 넣은 메시지를 순서대로 돌려주고, 다 쓰면 도구 요청 없이 answer로 답한다.
    error를 넣으면 호출할 때 그 예외를 낸다."""

    def __init__(self):
        self.answer = "가짜 답변"
        self.replies: list[AIMessage] = []
        self.error: Exception | None = None
        self.received = []

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.received.append(messages)
        if self.error:
            raise self.error
        if self.replies:
            return self.replies.pop(0)
        return AIMessage(content=self.answer)


# autouse: 테스트가 따로 요청하지 않아도 항상 적용된다.
# monkeypatch: 테스트하는 동안만 함수를 바꿔 끼우고, 끝나면 되돌린다.
@pytest.fixture(autouse=True)
def fake_llm(monkeypatch):
    fake = FakeChatLLM()
    monkeypatch.setattr("law_project.services.chat.make_llm", lambda settings: fake)
    return fake
