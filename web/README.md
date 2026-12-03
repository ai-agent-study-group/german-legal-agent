# Germany Life Agent

독일 거주 한국인을 위한 주거·임대 정보 안내 서비스의 프론트엔드입니다.
채팅 화면은 백엔드(`../backend`)의 `POST /v1/chat`을 브라우저에서 바로 호출합니다.
질문 하나를 보내고 답 하나를 받는 방식이며, 이전 대화는 보내지 않습니다.

**현재 백엔드 `create_answer`는 stub이라 고정 문구만 돌아옵니다.** agent(`../agent/legal_agent`) 연결은 백엔드 작업입니다.

## 실행

Node.js 20.9 이상, npm을 사용합니다. 프로젝트 폴더에서:

```bash
npm install
npm run dev
```

터미널에 표시된 주소(기본 http://localhost:3000)를 엽니다.
다른 앱이 3000번 포트를 사용하면 `npm run dev -- --port 3001`로 실행합니다.

- `/`: 주거·임대 채팅. 백엔드(`NEXT_PUBLIC_API_URL`, 기본 http://localhost:8000)의 `POST /v1/chat`을 브라우저에서 바로 호출합니다. 백엔드를 먼저 켜세요: `cd ../backend && uv run uvicorn law_project.main:app --port 8000`
- `/admin`: 스터디원용 페이지별 구현·학습 안내. 주소로 직접 접근하며 공개 메뉴에는 표시하지 않습니다.
- `/study`: 기존 주소를 `/admin`으로 이동합니다.

`.env.example`을 `.env`로 복사합니다. `NEXT_PUBLIC_*` 값은 브라우저 번들에 그대로 들어가므로 비밀 키(LLM API 키 등)를 넣지 마세요.

## 화면 뒤에서 일어나는 일

```text
자료 준비: 공식 웹 → Python 수집 → 검토 대기 파일 → 사람이 승인 → 앱 자료
질문 응답: 채팅(브라우저) → 백엔드 POST /v1/chat → 답변·출처·활동 기록
```

요청·응답 모양은 `lib/types.ts`, 호출 코드는 `lib/api.ts`에 있습니다.

예제는 공식 페이지 네 건을 2026-10-11에 원문과 대조해 작성한 짧은 한국어 요약입니다.
법률 전문가의 검수나 정확도 인증이 아닙니다. 모든 상황을 다루지 않으며 일반 정보 안내입니다.
주거 자료는 BGB §551·§568, 체류 자료는 Make it in Germany의 유학·전문인력 취업 안내입니다.
[자료 관리](docs/DATA.md)에서 원문 링크와 갱신 방법을 확인하세요.

## Python 자료 수집

Python 3.10 이상을 권장합니다. Node.js 앱과 별도로 실행합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r scripts/scrape/requirements.txt
python3 scripts/scrape/collect.py
```

Windows PowerShell에서는 활성화 명령 대신 `.venv\Scripts\Activate.ps1`을 사용합니다.
수집할 URL과 본문 위치는 `scripts/scrape/sources.json`에서 지정합니다.
스크립트는 `data/pending/<자료ID>.json`에만 저장합니다. 실패 시 기존 파일을 유지하고 종료 코드 1을 반환합니다.
자동 링크 탐색이나 정기 수집은 없습니다. 사이트가 바뀌면 본문 위치(selector)를 고쳐야 합니다.

**승인하기 전에 반드시** 원문과 본문을 비교하고, 메뉴·광고·중복 내용·개인정보를 제거합니다.
한국어 검색어를 확인하고, 데모 답변으로 사용할 경우 본문을 짧은 한국어 요약으로 편집해 `language`도 수정합니다.
그다음 검토한 자료 한 건만 승인합니다.

```bash
python3 scripts/scrape/review.py --approve housing-deposit
```

승인은 같은 ID의 앱 자료를 교체하므로 파일 변경 내용을 확인하세요.
앱은 `reviewed: true`인 자료만 읽습니다. 수집을 하지 않아도 동봉된 예제로 동작합니다.

## 공식 페이지 수집 예시

스크롤링(화면을 아래로 이동)과 스크래핑(페이지 내용을 가져오기)은 다릅니다.
현재 예제는 조문이 HTML에 포함되어 있어 스크롤 없이 본문을 추출합니다.
아래 링크를 열어 제목 아래 번호가 붙은 문단을 확인하세요. `.jurAbsatz`는 Python이 해당 문단을 고르는 이름(selector)입니다.

| 분야 | 실제 수집 페이지                                                                                  | 가져올 부분                           | 검토 대기 파일                        |
| ---- | ------------------------------------------------------------------------------------------------- | ------------------------------------- | ------------------------------------- |
| 주거 | [BGB §551 — 보증금](https://www.gesetze-im-internet.de/bgb/__551.html)                            | (1)~(4)항 조문 본문                   | data/pending/housing-deposit.json     |
| 주거 | [BGB §568 — 종료 통지](https://www.gesetze-im-internet.de/bgb/__568.html)                         | (1)~(2)항 조문 본문                   | data/pending/housing-termination.json |
| 체류 | [AufenthG §16b — 유학](https://www.gesetze-im-internet.de/aufenthg_2004/__16b.html)               | 각 항의 본문; 첫 검토는 (1)·(2)항부터 | data/pending/visa-study-law.json      |
| 체류 | [AufenthG §18b — 학위 소지 전문인력](https://www.gesetze-im-internet.de/aufenthg_2004/__18b.html) | 제목 아래 조문 본문                   | data/pending/visa-work-law.json       |

§18b 한 조문은 취업 요건 전체를 설명하지 않습니다. 관련 규정과 공식 안내를 함께 검토해야 합니다.

### 한 페이지로 실습하기

프로젝트 폴더에서 Python 환경을 준비한 뒤 실행합니다.

```bash
# 보증금 페이지 한 건만 검토 대기 파일로 수집
python3 scripts/scrape/collect.py --manifest scripts/scrape/deposit-example.json

# 원문과 data/pending/housing-deposit.json을 직접 비교한 뒤에만 실행
python3 scripts/scrape/review.py --approve housing-deposit
```

수집만 하면 앱 자료는 바뀌지 않습니다. 승인하면 같은 ID의 기존 앱 자료가 교체됩니다.
전체 네 건은 `python3 scripts/scrape/collect.py`로 수집합니다.
현재 `.jurAbsatz` 본문을 선택하고 메뉴·스타일·스크립트는 제외합니다. 페이지 제목과 키워드는 수집 목록에서 지정합니다.

[저장 파일 예시와 상세 검토 방법](docs/DATA.md#저장되는-json-구조) · 웹에서는 `/admin#collection-examples`에서 확인할 수 있습니다.

## 실습 안내

비개발자: 예시 질문 실행 → 활동 기록 확인 → 원문 비교 → 필요한 질문/검색어 작성.
개발 경험자: 각 주차의 함수 수정 → 같은 질문 다시 실행 → 결과 비교.
둘이 짝을 이루어 실행과 설정 변경을 함께 합니다.

1. **AI 연결:** `../agent/legal_agent/prompts.py`, `graph.py`에서 모델과 역할 설명을 살펴봅니다.
2. **자료 검색:** `../agent/legal_agent/search.py`에서 검색 결과를 개선합니다.
3. **에이전트:** `../agent/legal_agent/graph.py`, `tools.py`에서 도구 호출 흐름을 관찰합니다.
4. **평가:** `docs/EVALUATION.md`의 질문으로 두 팀이 서로 테스트합니다.

[4주 실습 안내](docs/STUDY.md) · [설계](docs/ARCHITECTURE.md) · [디자인](docs/DESIGN.md)

## 실제 AI를 연결할 위치

프론트는 고칠 필요가 없습니다. 백엔드 `services/chat.py`의 `create_answer`가 agent를 호출해
`answer`(Markdown) / `citations` / `activities`를 채우면 화면에 그대로 표시됩니다.

## 검증

```bash
npm run lint
npm run typecheck
npm test
npm run build
npm run test:scrape
```

Python 검증은 위 Python 의존성을 설치한 환경에서 실행합니다.
`npm start`는 빌드 후 프로덕션 모드로 실행합니다. 개발 서버가 실행 중일 때 같은 `.next`에 빌드하지 마세요.

대화는 브라우저 메모리에만 유지되며 새로고침·페이지 이동·초기화 시 사라집니다.
사용자가 초기화하면 진행 중 요청을 중단하고 늦게 도착한 결과를 무시합니다.
백엔드에는 매번 마지막 질문 하나만 전송합니다.
개발 중 브라우저 로그는 Next.js의 로컬 터미널에 출력될 수 있습니다. 실제 개인정보를 실습에 입력하지 마세요.

## 독립 프로젝트

judgenote의 UI 설정과 디자인 규칙을 참고했지만 실행 시 해당 폴더를 참조하지 않습니다.
Git 초기화·커밋·푸시와 공개 배포는 수행하지 않았습니다. 사용자가 직접 저장소에 올릴 수 있습니다.

## 실제 수집 확인

기본 수집 목록은 BGB §551·§568 및 AufenthG §16b·§18b입니다.
Make it in Germany는 자동 수집 요청에 브라우저 확인 화면을 반환합니다. 이를 우회하지 않습니다.
해당 사이트의 수집 예시는 portal-sources.json에 분리했고, 기본 실행은 공식 법령 사이트를 사용합니다.
기본 앱의 체류 예제는 사람이 확인한 포털 안내 요약을 유지합니다.
포털 수집 실패를 관찰하려면 `python3 scripts/scrape/collect.py --manifest scripts/scrape/portal-sources.json`을 실행하세요.

## 페이지별 구현 계획

| 화면      | 현재 구현                         | 다음 구현                                      | 주요 위치                                        |
| --------- | --------------------------------- | ---------------------------------------------- | ------------------------------------------------ |
| 홈·채팅   | 주거·임대 채팅, 백엔드 직접 호출  | agent 답변 연결 후 출처·활동 기록 확인         | app/page.tsx, components/chat-panel.tsx          |
| 내부 안내 | 페이지별 수정 위치·4주 실습       | 관리자 인증 후 자료 검토 기능                  | app/admin/page.tsx                               |
| 대화 API  | 백엔드 호출·에러 표시             | 인증 방식·응답 시간 제한                       | lib/api.ts, hooks/use-chat.ts                    |

## TODO와 구현 순서

### 1. 실제 모델 연결

- [ ] 백엔드 `create_answer`에서 agent를 호출합니다.
- [ ] 응답 시간에 맞춰 프론트 타임아웃(현재 20초)을 조정하거나 스트리밍을 검토합니다.
- [ ] 브라우저에 노출되지 않는 인증 방식을 정합니다.

### 2. 근거 자료와 평가

- [ ] 분야별 대표 질문 10개와 기대 근거를 정합니다.
- [ ] 자료를 확장하고 출처·확인 날짜·이용 조건을 검토합니다.
- [ ] 검색 실패와 설명 오류를 구분해 키워드/검색/프롬프트를 개선합니다.
- [ ] 법률 정보의 범위와 한계를 전문가 검토를 통해 정리합니다.

### 3. 공개 서비스 전 준비

- [ ] 관리자 로그인과 서버 측 권한 검사를 구현합니다.
- [ ] 관리자 전용 자료 조회·승인 기능과 해당 쓰기 API를 보호합니다.
- [ ] 개인정보 처리·대화 보관 정책·로그의 민감정보 제거를 정합니다.
- [ ] 서버 저장소를 선택하고 SourceRepository 구현을 교체합니다.
- [ ] 사용자별 사용량 제한과 운영 오류 관측을 추가합니다.
- [ ] 배포 환경·접근 키·도메인·모바일 동작을 검증합니다.

/admin은 현재 읽기 전용 안내 페이지이며 로그인이나 운영 관리 기능은 없습니다.
메뉴에서 숨기고 검색엔진에 noindex를 요청했지만 접근 권한 보호가 되지는 않습니다.
공개 배포 전 인증을 추가해야 합니다. 현재 단계에서는 자료 승인도 Python 명령으로 실행합니다.
Git 작업과 실제 서비스 배포는 사용자가 직접 진행합니다.
