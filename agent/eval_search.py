"""검색만 따로 점검한다: 독일어 검색어를 넣었을 때 정답 조문이 top-3 안에 나오는가?

    cd german-legal-agent/agent
    .venv/bin/python eval_search.py

LLM을 호출하지 않는다 (비용 0원, 몇 초면 끝난다).
검색어(query)는 "모델이 잘 썼다면 이렇게 썼을 것"이라는 가정으로 사람이 미리 적은 것이다.
그래서 한국어 질문을 독일어로 바꾸는 단계(모델이 하는 일)는 이 점검에 들어 있지 않다.

정답 조문(expect)은 조문 제목과 BGB 내용을 보고 정한 초안이다. 법률 전문가가 검증한 것이 아니다.
"이 질문에 이 조문이 검색되면 쓸 만하다"는 용도로만 쓴다. 틀린 것 같으면 고친다.
"""

from legal_agent.search import search

# q: 한국어 질문(사람이 읽는 용도) / query: search()에 넣는 독일어 검색어
# expect: 정답 조문 번호. 이 중 하나라도 top-3에 있으면 통과. ("551" -> 제목이 "BGB § 551 ..."로 시작)
CASES = [
    {"q": "보증금은 나눠 낼 수 있나요?", "query": "Mietsicherheit", "expect": ["551"]},
    {"q": "보증금 보관 방식은?", "query": "Mietsicherheit Anlage", "expect": ["551"]},
    {"q": "Kaution 정보가 궁금해요", "query": "Kaution", "expect": ["551"]},
    {"q": "임대계약 종료 통지는 어떻게 하나요?", "query": "Kündigung Form", "expect": ["568"]},
    {"q": "해지를 카톡으로 보내도 되나요?", "query": "Kündigung schriftlich", "expect": ["568"]},
    {"q": "집에 하자가 있으면 월세를 깎을 수 있나요?", "query": "Mietminderung Mangel", "expect": ["536"]},
    {"q": "집주인이 월세를 올리겠대요", "query": "Mieterhöhung", "expect": ["557", "558"]},
    {"q": "집주인이 계약을 해지할 수 있나요?", "query": "Kündigung Vermieter berechtigtes Interesse", "expect": ["573"]},
    {"q": "해지 통보는 얼마 전에 해야 하나요?", "query": "Kündigungsfrist", "expect": ["573c"]},
    {"q": "집을 비울 때 반환 의무는?", "query": "Rückgabe Mietsache", "expect": ["546"]},
    {"q": "월세를 밀리면 바로 쫓겨나나요?", "query": "fristlose Kündigung Zahlungsverzug", "expect": ["543"]},
    {"q": "친구에게 방을 빌려줘도 되나요?", "query": "Gebrauchsüberlassung Dritte", "expect": ["540", "553"]},
    {"q": "관리비는 어떻게 정해지나요?", "query": "Betriebskosten", "expect": ["556"]},
    {"q": "집이 팔리면 계약은 어떻게 되나요?", "query": "Kauf bricht nicht Miete", "expect": ["566"]},
    {"q": "집주인의 해지에 반대할 수 있나요?", "query": "Widerspruch Kündigung", "expect": ["574"]},
    {"q": "임대차 계약서는 서면이어야 하나요?", "query": "Form Mietvertrag", "expect": ["550"]},
]

TOP_K = 3  # 이 안에 정답이 있으면 통과
LOOK_K = 10  # 실패했을 때 정답이 몇 위인지 보려고 더 넓게 본다


def rank_of(hits, expect):
    """검색 결과 목록에서 정답이 처음 나오는 순위(1부터)를 돌려준다. 없으면 None."""
    for rank, hit in enumerate(hits, start=1):
        # startswith: 문자열이 ...로 시작하는가. 끝에 공백을 붙여서 "566"이 "566a"와 헷갈리지 않게 한다.
        if any(hit.source.title.startswith(f"BGB § {n} ") for n in expect):
            return rank
    return None


def main():
    passed = 0
    for case in CASES:
        hits = search("housing", case["query"], kind="law", top_k=LOOK_K)
        rank = rank_of(hits, case["expect"])
        ok = rank is not None and rank <= TOP_K
        passed += ok  # True는 1, False는 0으로 더해진다
        mark = "통과" if ok else "실패"
        where = f"{rank}위" if rank else "검색 결과에 없음"
        print(f"[{mark}] {case['q']}  | 검색어: {case['query']!r}  | 정답 § {'/'.join(case['expect'])}: {where}")
        if not ok:
            # 실패하면 실제로 무엇이 나왔는지 보여 준다 (원인을 찾는 단서)
            for h in hits[:TOP_K]:
                print(f"        나온 것: {h.source.title[:60]}")
            if not hits:
                print("        나온 것: (없음)")
    print(f"\ntop-{TOP_K} 적중: {passed}/{len(CASES)}")


if __name__ == "__main__":
    main()
