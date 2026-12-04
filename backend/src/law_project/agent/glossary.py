"""용어집: 일상 독일어 -> 자료(조문)에 실제로 쓰인 법률 용어.

예: "Kaution"으로 검색하면 조문이 나오지 않는다. 조문은 "Mietsicherheit"라고 쓴다.
추측해서 늘리지 말고, 검색이 실패한 사례를 확인하고 하나씩 추가한다.
키는 모두 소문자로 쓴다.
"""

GLOSSARY: dict[str, list[str]] = {
    "kaution": ["mietsicherheit"],
    "mietkaution": ["mietsicherheit"],
    "mietzins": ["miete"],
}
