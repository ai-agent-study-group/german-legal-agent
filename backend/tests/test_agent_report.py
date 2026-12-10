"""출처·활동 기록 테스트. 가짜 모델이 도구를 요청하게 해서 실제 검색·읽기를 거친다 (AI 호출 없음)."""

import pytest
from langchain_core.messages import AIMessage

from law_project.core.config import get_settings
from law_project.schemas.chat import Turn
from law_project.search.loader import DATA_FILES
from law_project.services.chat import create_answer

pytestmark = pytest.mark.skipif(
    not all((get_settings().data_dir / name).exists() for name in DATA_FILES),
    reason="수집 데이터 JSON이 없음",
)

QUESTION = [Turn(role="user", content="보증금 질문")]
SECTION_551 = "oldp:law:129455"
CASE_71894 = "oldp:case:71894"


def request(name, args, call_id):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id}])


def test_citations_come_from_read_sources(fake_llm):
    # 도구 요청 4번 + 최종 답 1번 = 모델 호출 5번 (상한)
    fake_llm.replies = [
        request("read_source", {"source_id": SECTION_551}, "2"),
        request("read_source", {"source_id": CASE_71894}, "3"),
        request("read_source", {"source_id": SECTION_551}, "4"),  # 같은 자료를 또 읽음
        request("read_source", {"source_id": "nope"}, "5"),  # 없는 id
    ]
    response = create_answer("housing", QUESTION)

    assert [c.id for c in response.citations] == [SECTION_551, CASE_71894]  # 중복·없는 id 제외
    law, case = response.citations
    assert law.kind == "law" and law.url == "https://www.gesetze-im-internet.de/bgb/__551.html"
    assert law.date == "2026-03-29"
    assert case.kind == "case" and case.date == "2017-06-14"


def test_activities_follow_tool_calls(fake_llm):
    fake_llm.replies = [
        request("search_sources", {"query": "Mietsicherheit"}, "1"),
        request("read_source", {"source_id": SECTION_551}, "2"),
    ]
    activities = create_answer("housing", QUESTION).activities

    assert [(a.type, a.detail) for a in activities] == [
        ("search", "Mietsicherheit"),
        ("read", "BGB § 551 Begrenzung und Anlage von Mietsicherheiten"),
        ("answer", ""),
    ]


def test_searched_but_not_read_is_not_a_citation(fake_llm):
    fake_llm.replies = [request("search_sources", {"query": "Mietsicherheit"}, "1")]
    assert create_answer("housing", QUESTION).citations == []


def test_answer_with_unseen_section_gets_warning(fake_llm):
    fake_llm.replies = [request("read_source", {"source_id": SECTION_551}, "1")]
    fake_llm.answer = "§ 551에 따라 나눠 낼 수 있습니다. § 126b도 보세요."
    response = create_answer("housing", QUESTION)

    assert response.answer.startswith(fake_llm.answer)
    assert "§ 126b" in response.answer.split("⚠️")[1]
    assert (response.activities[-1].type, response.activities[-1].detail) == ("error", "§ 126b")
