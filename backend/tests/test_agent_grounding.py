"""근거 검사 테스트. 실제로 있었던 사례(§ 568만 읽고 § 126b를 덧붙임)를 그대로 넣었다."""

from law_project.agent.grounding import cited_sections, seen_sections, unsupported_sections

READ_568 = (
    '<source id="oldp:law:129510" type="law" title="BGB § 568 Form und Inhalt der Kündigung" url="...">\n'
    "(1) Die Kündigung des Mietverhältnisses bedarf der schriftlichen Form.\n"
    "(2) Der Vermieter soll den Mieter auf die Möglichkeit, die Form und die Frist des Widerspruchs "
    "nach den §§ 574 bis 574b rechtzeitig hinweisen.\n</source>"
)


def test_cited_sections_reads_both_styles():
    answer = "BGB § 568(1)에 따라 ... § 551 Abs. 4 ... 제 573c조 ... 551조"
    assert cited_sections(answer) == ["568", "551", "573c"]


def test_korean_particle_after_number():
    assert cited_sections("§ 551에 따르면 § 126b에 의해") == ["551", "126b"]


def test_paragraph_number_is_not_a_section():
    assert cited_sections("§ 551 제 2항") == ["551"]


def test_seen_sections_include_ranges_in_text():
    assert {"568", "574", "574b"} <= seen_sections([READ_568])


def test_invented_section_is_flagged():
    answer = "BGB § 568(1)은 서면을 요구합니다. § 126b에 따라 전자 서명을 쓰면 됩니다. § 574 참고."
    assert unsupported_sections(answer, [READ_568]) == ["126b"]


def test_no_flag_when_all_sections_were_seen():
    assert unsupported_sections("§ 568과 §§ 574b를 보세요", [READ_568]) == []
