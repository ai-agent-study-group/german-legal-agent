"""근거 검사: 답변에 나온 조문 번호가 모델이 실제로 본 자료(검색 결과, 읽은 본문)에 있는지 확인한다.

모델은 지시문으로 막아도 기억으로 조문을 덧붙일 때가 있다 (예: 자료에 없는 § 126b).
AI를 호출하지 않는 일반 코드라서 비용이 없고, 같은 입력에는 항상 같은 결과가 나온다.

한계: 조문 번호만 본다. 번호 없이 지어낸 설명이나, 번호는 맞는데 내용을 틀리게 요약한 것은 못 잡는다.
"""

import re

# 답변 속 조문 번호: "§ 551", "§§ 573c", "551조", "제 551조". 번호 뒤 소문자 한 글자까지 (예: 566a).
# \b(단어 경계)는 쓰지 않는다. 한글도 글자로 쳐서 "§ 551에"처럼 조사가 붙으면 경계가 없다고 본다.
# 대신 (?![0-9a-z]): "바로 뒤에 숫자나 영문 소문자가 오지 않는다".
ANSWER_SECTION = re.compile(r"§§?\s*(\d+[a-z]?)(?![0-9a-z])|(\d+[a-z]?)\s*조")
# 자료 속 "§" 표시 뒤 짧은 구간. "§§ 574 bis 574b"처럼 범위로 적힌 번호도 모으려고 문장 끝(. ; 줄바꿈) 전까지 본다.
SOURCE_SECTION_RUN = re.compile(r"§§?[^.;\n]{0,40}")
NUMBER = re.compile(r"\b\d+[a-z]?\b")


def cited_sections(answer: str) -> list[str]:
    """답변에 나온 조문 번호를 나온 순서대로, 중복 없이."""
    found: list[str] = []
    for match in ANSWER_SECTION.finditer(answer):
        number = match.group(1) or match.group(2)  # 두 패턴 중 맞은 쪽
        if number not in found:
            found.append(number)
    return found


def seen_sections(source_texts: list[str]) -> set[str]:
    """도구 결과에 나온 조문 번호 (조문 제목, 본문 속 참조 조문 포함)."""
    seen: set[str] = set()
    for text in source_texts:
        for run in SOURCE_SECTION_RUN.findall(text):
            seen.update(NUMBER.findall(run))
    return seen


def unsupported_sections(answer: str, source_texts: list[str]) -> list[str]:
    """답변에는 있지만 자료에서는 보지 못한 조문 번호."""
    seen = seen_sections(source_texts)
    return [number for number in cited_sections(answer) if number not in seen]
