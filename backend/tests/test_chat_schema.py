"""응답 모양(schema) 테스트. 잘못된 값이 들어오면 Pydantic이 막는지 확인."""

import pytest
from pydantic import ValidationError

from law_project.schemas.chat import Activity, ChatResponse, Citation


def test_citation_accepts_law_and_case():
    law = Citation(id="oldp:law:129455", title="BGB § 551", url="https://example.com", kind="law", date="2026-03-29")
    case = Citation(id="oldp:case:486012", title="BGH VIII ZR 51/20", url="https://example.com", kind="case")
    assert law.kind == "law"
    assert case.date is None  # date는 없어도 됨


def test_citation_rejects_unknown_kind():
    with pytest.raises(ValidationError):
        Citation(id="x", title="x", url="https://example.com", kind="scraped")  # 데모 값은 이제 안 됨


def test_response_defaults_to_empty_lists():
    res = ChatResponse(answer="답변")
    assert res.citations == []
    assert res.activities == []


def test_activity_detail_is_optional():
    assert Activity(type="answer", label="답변 작성").detail == ""