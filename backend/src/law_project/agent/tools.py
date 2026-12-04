"""모델이 부를 수 있는 도구. search/service.py의 search(), read()를 모델이 읽기 좋은 문자열로 감싼다.

도구는 문자열을 돌려준다. 모델은 그 문자열을 읽고 다음 행동을 정한다.
함수의 docstring(따옴표 세 개 설명)은 모델에게 그대로 전달되는 도구 설명서다. 고치면 모델의 행동이 달라진다.
"""

import re

from langchain_core.tools import tool

from law_project.agent.glossary import GLOSSARY
from law_project.schemas.document import Document
from law_project.search.service import read, search

EXCERPT_CHARS = 300  # 검색 결과 한 건의 발췌 길이. 길수록 모델 호출 비용(토큰)이 늘어난다
READ_MAX_CHARS = 4000  # 본문을 읽을 때 돌려주는 최대 길이


def expand_query(query: str) -> str:
    """검색어에 용어집의 법률 용어를 덧붙인다. 이미 있는 단어는 다시 넣지 않는다 (점수가 두 번 더해지지 않게)."""
    words = re.findall(r"\w+", query.lower())
    extra: list[str] = []
    for word in words:
        for term in GLOSSARY.get(word, []):
            if term not in words and term not in extra:
                extra.append(term)
    return " ".join([query, *extra])


def source_url(document: Document) -> str:
    """답변에 인용할 주소. 조문은 공식 사이트 주소를 우선하고, 판례는 그 칸이 없어서 source_url을 쓴다."""
    return getattr(document, "official_source_url", None) or document.source_url


def make_tools(domain: str) -> list:
    """분야(domain)를 고정한 도구 두 개를 만든다.

    분야는 모델이 아니라 호출하는 쪽(API 요청)이 정한다. 그래서 도구 인자에는 domain이 없다.
    """

    @tool
    def search_sources(query: str) -> str:
        """독일 임대차법 조문(law)과 판례(case)를 키워드로 검색한다.
        자료는 독일어이므로 query는 독일어 법률 용어 몇 개로 쓴다 (예: Mietminderung Mangel). 문장으로 쓰지 않는다.
        결과에는 자료 id와 짧은 발췌만 나온다. 본문과 출처 주소는 read_source로 읽는다."""
        hits = search(expand_query(query), domain)
        if not hits:
            return "검색 결과 없음. 다른 독일어 법률 용어로 다시 검색해 보세요."
        lines = [f"검색 결과 {len(hits)}건 (조문, 판례 순):"]
        for number, hit in enumerate(hits, start=1):
            excerpt = hit.excerpt[:EXCERPT_CHARS].replace("\n", " ")
            lines.append(f"{number}. id={hit.id} | {hit.type} | {hit.title}\n   발췌: {excerpt}")
        return "\n".join(lines)

    @tool
    def read_source(source_id: str) -> str:
        """search_sources 결과에서 얻은 id로 본문과 출처 주소를 읽는다. 본문이 길면 앞부분만 돌려준다."""
        document = read(source_id)
        # read()는 분야를 가리지 않으므로 여기서 확인한다.
        if document is None or document.domain != domain:
            return f"id를 찾을 수 없음: {source_id}. search_sources 결과에 나온 id를 그대로 써야 합니다."
        text = document.text[:READ_MAX_CHARS]
        note = f"\n[이하 생략: 앞 {READ_MAX_CHARS}자만 표시]" if len(document.text) > READ_MAX_CHARS else ""
        # 본문은 외부에서 온 자료다. <source> 태그로 감싸 자료의 경계를 표시한다 (프롬프트에서 지시로 따르지 않게 한다).
        return (
            f'<source id="{document.id}" type="{document.type}" title="{document.title}" url="{source_url(document)}">\n'
            f"{text}{note}\n</source>"
        )

    return [search_sources, read_source]
