"""create_answer()와 /v1/chat의 오류 처리 테스트. AI를 호출하지 않는다 (conftest.py의 fake_llm)."""

import groq
import httpx
from fastapi.testclient import TestClient
from langgraph.errors import GraphRecursionError
from pydantic import SecretStr

from law_project.agent.graph import make_llm
from law_project.core.config import Settings, get_settings
from law_project.main import create_app
from law_project.schemas.chat import Turn
from law_project.services.chat import LIMIT_ANSWER, UNSUPPORTED_DOMAIN_ANSWER, create_answer

QUESTION = [Turn(role="user", content="보증금 질문")]


def post_chat(messages):
    settings = Settings(app_env="local", api_token=SecretStr("t"))
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings
    body = {"domain": "housing", "messages": messages}
    return TestClient(app).post("/v1/chat", json=body, headers={"Authorization": "Bearer t"})


def test_whole_history_goes_to_model(fake_llm):
    history = [
        Turn(role="user", content="첫 질문"),
        Turn(role="assistant", content="첫 답"),
        Turn(role="user", content="이어지는 질문"),
    ]
    assert create_answer("housing", history).answer == "가짜 답변"
    sent = fake_llm.received[0]
    assert [m.type for m in sent[1:]] == ["human", "ai", "human"]  # sent[0]은 지시문
    assert sent[-1].content == "이어지는 질문"


def test_unsupported_domain_does_not_call_model(fake_llm):
    assert create_answer("visa", QUESTION).answer == UNSUPPORTED_DOMAIN_ANSWER
    assert fake_llm.received == []


def test_call_limit_returns_guide_message(fake_llm):
    fake_llm.error = GraphRecursionError()
    response = create_answer("housing", QUESTION)
    assert response.answer == LIMIT_ANSWER
    assert response.activities[-1].type == "limit"


def test_model_connection_error_is_503(fake_llm):
    fake_llm.error = groq.APIConnectionError(request=httpx.Request("POST", "https://example.invalid"))
    res = post_chat([{"role": "user", "content": "보증금 질문"}])
    assert res.status_code == 503
    assert res.json() == {"detail": "자료 또는 제공자 설정을 확인해주세요."}


def test_empty_api_key_is_503(monkeypatch):
    # 가짜 모델 대신 진짜 make_llm에 빈 키를 준다. 키 검사에서 멈추므로 호출은 일어나지 않는다.
    monkeypatch.setattr("law_project.services.chat.make_llm", lambda s: make_llm(Settings(groq_api_key="")))
    assert post_chat([{"role": "user", "content": "보증금 질문"}]).status_code == 503
