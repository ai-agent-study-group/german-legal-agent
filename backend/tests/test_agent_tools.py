"""agent 도구 테스트. AI 모델은 호출하지 않는다."""

import pytest

from law_project.agent.tools import EXCERPT_CHARS, expand_query, make_tools
from law_project.core.config import get_settings
from law_project.search.loader import DATA_FILES

needs_data = pytest.mark.skipif(
    not all((get_settings().data_dir / name).exists() for name in DATA_FILES),
    reason="수집 데이터 JSON이 없음",
)

SECTION_551 = "oldp:law:129455"  # BGB § 551


def tools_by_name(domain="housing"):
    return {t.name: t for t in make_tools(domain)}


def test_expand_query_adds_legal_term_once():
    assert expand_query("Kaution") == "Kaution mietsicherheit"
    assert expand_query("Kaution Mietsicherheit") == "Kaution Mietsicherheit"
    assert expand_query("Kaution Mietkaution") == "Kaution Mietkaution mietsicherheit"


@needs_data
def test_search_with_everyday_word_finds_section_551():
    result = tools_by_name()["search_sources"].invoke({"query": "Kaution"})
    assert SECTION_551 in result


@needs_data
def test_search_excerpt_is_cut():
    result = tools_by_name()["search_sources"].invoke({"query": "Mietsicherheit"})
    excerpts = [line.split("발췌: ", 1)[1] for line in result.splitlines() if "발췌: " in line]
    assert excerpts
    assert all(len(e) <= EXCERPT_CHARS for e in excerpts)


@needs_data
def test_read_law_uses_official_url():
    result = tools_by_name()["read_source"].invoke({"source_id": SECTION_551})
    assert 'url="https://www.gesetze-im-internet.de/bgb/__551.html"' in result


@needs_data
def test_read_rejects_unknown_id_and_other_domain():
    assert "찾을 수 없음" in tools_by_name()["read_source"].invoke({"source_id": "nope"})
    assert "찾을 수 없음" in tools_by_name("visa")["read_source"].invoke({"source_id": SECTION_551})
