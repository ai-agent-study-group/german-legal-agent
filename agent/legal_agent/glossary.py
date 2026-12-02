"""용어집: 모델이 쓰기 쉬운 단어 -> 자료에 실제로 쓰인 법률 용어.

자료(BGB 조문)는 법률 용어로 쓰여 있어서, 일상 독일어로 검색하면 한 건도 안 나올 수 있다.
예: "Kaution"은 자료에 없고 같은 뜻의 법률 용어는 "Mietsicherheit"다.
검색어에 왼쪽 단어가 있으면 오른쪽 단어도 함께 찾는다 (원래 단어는 그대로 둔다).

채우는 방법: 추측해서 늘리지 말고, 검색이 실패한 사례(eval_search.py의 실패 출력)를 보고 하나씩 추가한다.
키는 모두 소문자로 쓴다 (검색할 때 소문자로 바꾸기 때문이다).
"""

GLOSSARY: dict[str, list[str]] = {
    "kaution": ["mietsicherheit"],
    "mietkaution": ["mietsicherheit"],
    "mietzins": ["miete"],
}
