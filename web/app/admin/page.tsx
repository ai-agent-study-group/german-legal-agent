import { SourceCollectionGuide } from "@/components/source-collection-guide";
import Link from "next/link";
import { ArrowRight, Code2, Users, Check } from "lucide-react";
export const metadata = {
  title: "내부 구현 가이드",
  robots: { index: false, follow: false },
};
const weeks = [
  {
    num: "01",
    title: "AI와 대화하기",
    goal: "질문과 담당 역할을 전달하면 답변이 어떻게 바뀔까요?",
    dev: "모델 연결 자리를 살펴보고, 선택한 AI의 어댑터를 연결합니다.",
    everyone: "같은 질문을 다른 역할 설명으로 실행하고 답변을 비교합니다.",
    file: "agent/legal_agent/prompts.py · graph.py",
  },
  {
    num: "02",
    title: "자료를 찾아 읽기",
    goal: "AI에게 근거 자료를 주면 무엇이 달라질까요?",
    dev: "Python 수집 예제를 실행하고 검색·읽기 함수를 수정합니다.",
    everyone:
      "원문과 수집 결과를 비교하고, 검색에 필요한 한국어 키워드를 추가합니다.",
    file: "scripts/scrape/ · agent/legal_agent/search.py",
  },
  {
    num: "03",
    title: "도구를 쓰는 에이전트",
    goal: "언제 검색하고, 언제 사용자에게 되물어야 할까요?",
    dev: "실제 모델의 도구 요청을 실행 루프에 연결합니다.",
    everyone: "활동 기록을 보고 도구 선택과 추가 질문이 적절한지 확인합니다.",
    file: "agent/legal_agent/graph.py · tools.py",
  },
  {
    num: "04",
    title: "실패를 찾아 개선하기",
    goal: "답변이 잘못됐을 때 어느 부분을 고쳐야 할까요?",
    dev: "검색·맥락·실행 오류를 구분해 수정하고 재검증합니다.",
    everyone: "주거·비자 팀이 서로 테스트하고 수정 전후 결과를 발표합니다.",
    file: "docs/EVALUATION.md · tests/",
  },
];
export default function Admin() {
  return (
    <main id="main" className="page-shell py-12 sm:py-16">
      <section className="max-w-2xl">
        <p className="eyebrow mb-4">INTERNAL GUIDE · ADMIN</p>
        <h1 className="text-4xl font-semibold leading-tight tracking-tight">
          페이지별 구현 가이드와
          <br />
          스터디 실습 안내.
        </h1>
        <p className="mt-5 text-base leading-8 text-slate-500">
          웹은 준비되어 있습니다. 질문을 보내는 것부터 자료를 찾고 읽는
          에이전트까지, 동작을 관찰하며 직접 만들어봅니다.
        </p>
      </section>
      <p className="mt-6 rounded-xl bg-slate-100 p-4 text-sm leading-7 text-slate-600">
        스터디원용 내부 안내입니다. 공개 메뉴에는 연결하지 않습니다. 현재 로그인
        보호는 없으므로 주소를 아는 사람은 열 수 있습니다. 공개 배포 전 관리자
        인증을 구현해야 합니다.
      </p>
      <SourceCollectionGuide />
      <section
        className="mt-10 space-y-4"
        aria-labelledby="implementation-title"
      >
        <h2 id="implementation-title" className="section-title">
          각 페이지는 어떻게 만들까요?
        </h2>
        {[
          {
            route: "/",
            title: "주거·임대 채팅",
            files: "app/page.tsx · components/chat-panel.tsx · lib/api.ts",
            now: "질문 하나를 백엔드 POST /v1/chat에 보내고 답변·출처·활동 기록을 표시합니다.",
            steps: [
              "백엔드를 켜고(backend/) 예시 질문으로 요청이 오가는지 확인합니다.",
              "답변은 Markdown으로, 출처는 법 조항·판례 칩으로 보여줍니다.",
              "agent 연결 후 출처와 활동 기록이 실제로 채워지는지 확인합니다.",
            ],
          },
          {
            route: "POST /v1/chat",
            title: "답변이 만들어지는 서버 (백엔드)",
            files:
              "backend/src/law_project/services/chat.py · agent/legal_agent/",
            now: "현재는 stub으로 고정 문구를 돌려줍니다.",
            steps: [
              "create_answer에서 agent를 호출해 answer·citations·activities를 채웁니다.",
              "응답 시간 제한과 사용량 제한을 정합니다.",
              "브라우저에 노출되지 않는 인증 방식을 정합니다.",
            ],
          },
          {
            route: "자료 준비",
            title: "Python 수집과 검토",
            files:
              "scripts/scrape/ · data/pending/ · backend/src/law_project/search/",
            now: "공식 페이지를 검토 대기 파일로 수집하고 사람이 승인한 자료만 읽습니다.",
            steps: [
              "수집 URL과 본문 위치를 sources.json에 지정합니다.",
              "원문과 수집 결과를 비교하고 한국어 키워드를 보완합니다.",
              "review.py로 승인한 뒤 채팅의 검색 결과를 확인합니다.",
            ],
          },
          {
            route: "/admin",
            title: "내부 안내 페이지",
            files: "app/admin/page.tsx · README.md · docs/STUDY.md",
            now: "페이지별 구현 안내와 4주 학습 과정을 모아 직접 주소로 접근합니다.",
            steps: [
              "스터디 질문과 구현 방법을 업데이트합니다.",
              "공개 배포 전 서버에서 관리자 로그인과 권한을 확인합니다.",
              "추후 자료 검토 기능을 붙일 때 쓰기 API도 관리자 권한으로 보호합니다.",
            ],
          },
        ].map((item) => (
          <article key={item.route} className="soft-card p-6">
            <p className="eyebrow text-blue-600">{item.route}</p>
            <h3 className="mt-2 text-lg font-semibold">{item.title}</h3>
            <p className="mt-3 text-sm leading-7 text-slate-600">
              현재: {item.now}
            </p>
            <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm leading-7 text-slate-600">
              {item.steps.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
            <p className="mt-4 break-words rounded-xl bg-slate-50 p-3 font-mono text-xs leading-6 text-slate-600">
              수정 위치: {item.files}
            </p>
          </article>
        ))}
      </section>
      <h2 className="section-title mt-14">4주 실습 순서</h2>
      <section className="mt-10 grid gap-4 sm:grid-cols-3">
        {[
          ["LLM 연결", "질문을 보내고 답변을 받습니다."],
          ["자료 기반 챗봇", "코드가 자료를 찾아 모델에 전달합니다."],
          [
            "도구 사용 에이전트",
            "모델이 필요한 도구와 다음 행동을 선택합니다.",
          ],
        ].map(([title, text], i) => (
          <div className="soft-card p-6" key={title}>
            <p className="eyebrow text-blue-600">STEP {i + 1}</p>
            <h2 className="mt-3 font-semibold">{title}</h2>
            <p className="mt-3 text-sm leading-7 text-slate-500">{text}</p>
          </div>
        ))}
      </section>
      <p className="mt-5 rounded-xl bg-amber-50 px-5 py-4 text-sm leading-7 text-amber-900">
        현재 웹은 도구 흐름을 보여주는 규칙 기반 데모입니다. 실제 모델을 연결한
        뒤 ‘모델이 행동을 선택하는 과정’을 실습합니다.
      </p>
      <section className="mt-14 space-y-5">
        {weeks.map((w) => (
          <article
            className="soft-card grid gap-6 p-6 sm:p-8 md:grid-cols-[180px_1fr]"
            key={w.num}
          >
            <div>
              <p className="eyebrow text-blue-600">WEEK {w.num}</p>
              <h2 className="mt-3 text-xl font-semibold">{w.title}</h2>
            </div>
            <div>
              <p className="text-sm font-medium leading-7">{w.goal}</p>
              <div className="mt-4 space-y-3 text-sm leading-7 text-slate-500">
                <p className="flex gap-3">
                  <Code2 size={17} className="mt-1 shrink-0" />
                  {w.dev}
                </p>
                <p className="flex gap-3">
                  <Users size={17} className="mt-1 shrink-0" />
                  {w.everyone}
                </p>
              </div>
              <p className="mt-5 break-words rounded-xl bg-slate-50 px-4 py-3 font-mono text-xs text-slate-500">
                실습 위치: {w.file}
              </p>
            </div>
          </article>
        ))}
      </section>
      <section className="mt-12 grid gap-8 rounded-3xl bg-slate-900 p-8 text-white sm:grid-cols-2">
        <div>
          <h2 className="text-xl font-semibold">개발 경험이 없어도 괜찮아요</h2>
          <p className="mt-4 text-sm leading-8 text-slate-400">
            실제 질문을 만들고, 원문을 확인하고, 안내 규칙을 고쳐보세요. 개발
            경험자와 짝을 이루어 실행과 설정 변경도 직접 해봅니다.
          </p>
        </div>
        <div>
          <h2 className="text-xl font-semibold">마지막에 보여줄 세 가지</h2>
          <ul className="mt-4 space-y-3 text-sm text-slate-300">
            {[
              "자료를 찾고 출처와 함께 답하기",
              "정보가 부족하면 추가 질문하기",
              "자료가 없으면 확인 불가 안내하기",
            ].map((t) => (
              <li className="flex items-center gap-2" key={t}>
                <Check size={16} className="text-blue-300" />
                {t}
              </li>
            ))}
          </ul>
        </div>
      </section>
      <div className="mt-8 flex flex-wrap items-center justify-between gap-4 text-sm text-slate-500">
        <p>주 1회 · 2시간 · 질문 3개를 비교하는 작은 과제</p>
        <Link
          href="/housing"
          className="flex items-center gap-2 font-medium text-blue-600"
        >
          데모부터 살펴보기
          <ArrowRight size={16} />
        </Link>
      </div>
    </main>
  );
}
