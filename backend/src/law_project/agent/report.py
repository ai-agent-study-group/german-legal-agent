"""agent가 남긴 메시지 기록에서 출처(citations)와 활동 기록(activities)을 만든다.

모델이 쓴 답변 글에서 뽑지 않고, 모델이 실제로 요청한 도구 호출에서 만든다.
그래서 출처 카드에는 실제로 읽은 자료만 올라간다.
AI를 호출하지 않는 일반 코드다.
"""

from law_project.agent.tools import source_url
from law_project.schemas.chat import Activity, Citation
from law_project.search.service import read


def tool_calls(messages: list) -> list[dict]:
    """모델이 요청한 도구 호출을 순서대로 모은다. 각 항목: {"name": ..., "args": {...}, "id": ...}"""
    calls = []
    for message in messages:
        calls.extend(getattr(message, "tool_calls", None) or [])  # 도구 요청이 없는 메시지는 빈 목록
    return calls


def citations_from(messages: list, domain: str) -> list[Citation]:
    """read_source로 읽은 자료를 출처로 만든다. 같은 자료는 한 번만, 없는 id는 건너뛴다."""
    citations: list[Citation] = []
    seen: set[str] = set()
    for call in tool_calls(messages):
        if call["name"] != "read_source":
            continue
        document = read(call["args"].get("source_id", ""))
        if document is None or document.domain != domain or document.id in seen:
            continue
        seen.add(document.id)
        # 조문은 개정일(revision_date), 판례는 판결일(date). 날짜 객체라서 "YYYY-MM-DD" 문자열로 바꾼다.
        day = getattr(document, "revision_date", None) or getattr(document, "date", None)
        citations.append(
            Citation(
                id=document.id,
                title=document.title,
                url=source_url(document),
                kind=document.type,
                date=day.isoformat() if day else None,
            )
        )
    return citations


def activities_from(messages: list) -> list[Activity]:
    """도구 호출을 화면에 보여 줄 활동 기록으로 바꾼다."""
    activities: list[Activity] = []
    for call in tool_calls(messages):
        args = call["args"]
        if call["name"] == "search_sources":
            activities.append(Activity(type="search", label="자료 검색", detail=args.get("query", "")))
        elif call["name"] == "read_source":
            document = read(args.get("source_id", ""))
            title = document.title if document else f"찾을 수 없는 자료 ({args.get('source_id', '')})"
            activities.append(Activity(type="read", label="자료 읽기", detail=title))
    return activities
