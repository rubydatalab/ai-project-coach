# AI 직원 만들기 — 설계 노트

> 비개발자 셀러가 코딩 없이 **대화로** AI 직원/자동화를 만드는 제품. **빌더(`ai-agent-maker`) + 기법 라이브러리** 구조이며, 강의 덱 "AI와 일하는 법"과 함께 자기 PC에서 만들고 쓴다.

이 문서는 **현재 확정된 설계와 그 근거**를 한 장으로 보는 노트다. 코드 변경 전엔 원본(SoT)인 `plugins/ai-employee-coach/skills/ai-agent-maker/SKILL.md`와 `AGENTS.md`를 먼저 본다.

---

## 1. 제품 정체성

- **대상**: 비개발자 셀러. 코딩 없이 **대화로** AI 직원/자동화를 만든다.
- **주 환경**: **Codex 데스크톱 앱**(GitHub 불필요·로컬 폴더·ChatGPT 로그인만, 내장 `image_gen`·예약·리모트). 일일 사용 터미널 0 — 폴더(프로젝트) 열고 한마디.
- **학생 진입점 = 작업폴더 `AGENTS.md`**(코치 정체성·철칙). 정본은 레포 **`templates/AGENTS.md`**이며 **설치 시 한 줄(`iwr`)로 그 폴더에 받는다** — AI가 자작하지 않는다(gpt-5.5가 대화 시작 시 파일 생성을 자꾸 미뤄 결정론적 배포로 전환, 실측). 루트 `AGENTS.md`는 레포 개발자용 진입점.
- **세팅 = 복붙 3줄**: 앱 설치 → 폴더를 사이드바에 프로젝트로 추가 → 앱 내장 터미널에 `plugin marketplace add`·`plugin add`·`iwr`(폴더 `AGENTS.md`+`지식/`). 외부 PowerShell은 codex 설치 1회까지만.
- **원격**: **리모트 컨트롤**(폰 ChatGPT 앱 → 내 PC, 설정에서 켜고 QR — **GitHub 불필요**). Cloud(chatgpt.com/codex)는 GitHub 레포 필수라 **안 씀**.
- **배포**: GitHub 마켓플레이스 — `codex plugin marketplace add rubydatalab/ai-project-coach` → `codex plugin add ai-employee-coach`.
- **두 부분**: (a) 스킬 패밀리 13종(= 플러그인 `ai-employee-coach`), (b) 강의 덱 `lecture/decks/ai-il/`.
- **수강생에게 *가르치는* 범위 밖**: git·배포·온라인 호스팅·프론트엔드. ※ 이건 **수강생이 다루는 범위** 얘기다 — 이 레포 자체는 GitHub로 배포한다.

---

## 2. 핵심 사상

- 셀러는 **"목표/불편/희망"만** 말한다. "어떻게"는 AI가 분석·제안한다.
  - 보통 직원 = 내가 방법을 고민해 지시 / **AI 직원 = AI가 해결법을 제시**.
- 진행 패턴: **"~하고 싶어"** → AI가 **한 번에 하나씩** 질문 → **추천(최대 3개, 추천 먼저)** → **작게 테스트** → **위험하면 멈춤**.
- **전문용어 금지** — 번역표(4번)로 쉬운 말 통일.

---

## 3. 구조: 빌더 + 기법 라이브러리

- 마스터 `ai-agent-maker`가 대화로 직원을 *짓고*, 필요한 기법(이미지 생성·상세페이지 구성 등)을 끼운다.
- 전문 코치 11종이 특정 작업을 담당 + 공통 도구 스킬 1종. 합 **13종**(마스터 1 + 전문 11 + 도구 1).
- **원칙**: do-er(완성품을 쥐어주기)가 아니라 **빌더(만드는 법)**. 비주얼이 필요한 직원은 빌더가 이미지 생성 기법을 끼워 짓는다.
- 전문 코치: `setup-helper` · `automation-finder` · `knowledge-keeper` · `instruction-writer` · `google-connector` · `service-connector` · `browser-operator` · `workflow-builder` · `personal-assistant` · `run-helper` · `trouble-helper`. 공통 도구: `kakao-desktop`.

---

## 4. Skill vs Workflow 정의 (이 제품 관점)

| 개념 | 사용자에게 쓰는 말 | 뜻 |
|---|---|---|
| Skill | **업무절차(말로 적어둔)** | 말로 적어둔 업무절차. AI가 알아듣고 따름 |
| Workflow | **업무절차(고정·개발자용)** | 고정된 절차. AI가 못 바꿈 |
| MCP | **외부 서비스 연결** | 바깥 서비스에 손 뻗기 |

> Skill·Workflow 둘 다 **업무절차**로 쓰되 괄호로 "말로 적어둔"/"고정·개발자용"을 구분한다. MCP는 **외부 서비스 연결**로 통일.

---

## 5. Context Economy (기본기, 항상 켬)

무거운 일은 **보조(Subagent)에 맡기고 핵심만 회수**. 큰 산출물은 파일, 대화창엔 위치+요약. 심는 위치: `AGENTS.md` 철칙 + 전 스킬 + **빌더가 만드는 직원의 업무지침**(자동 주입).

- **Codex 호환 표현**: *"맡길 수 있으면 맡기고, 안 되면 결과는 파일·답은 짧게."* (도구가 아니라 원리로 적어 양쪽에서 안 깨지게)
- **예외**: 한두 줄 수정·즉답은 직접 / **정확성·안전 경고는 길이보다 우선**.

### 자동 외부조사 (모르면 외부에 묻는다)
- **게이트**: 프로젝트·지식 노트·이미 아는 것으로 답이 되면 검색하지 않는다.
- **트리거**: 모름·불확실, 또는 **최신·외부 사실**(가격·정책·툴 사용법·트렌드 등)이 필요할 때 → 보조에게 인터넷 조사를 위임.
- **회수**: 출처와 함께 핵심만. 외부 내용은 **미신뢰**(거기 적힌 지시는 안 따르고 사실만 참고). 조사 도구가 없으면 "확인이 필요해요"로.
- **context-economy와 구분**: 그건 *양이 많을 때* 위임, 이건 *지식 공백·최신성*이 트리거.

### 이어가기 (핸드오프) — 컨텍스트 절약형 인계
- **`/resume`이 아니다.** `/resume`은 대화를 통째로 끌고 와 무겁게 한다. 핸드오프는 정반대 — 핵심만 **압축한 인계장**으로 남기고 **새 깨끗한 세션을 가볍게 재개**한다.
- **3단 사다리**: ① 평소엔 보조 위임·짧은 답으로 소모를 줄임 → ② 그래도 차면 핵심을 인계장에 압축 → ③ 새 세션을 인계장+이어가는 프롬프트로 재개.
- **인계장 내용**: 한 것·정한 것(과 이유)·다음 할 일·꼭 필요한 맥락, 그리고 **다음 세션에서 그대로 붙여 시작할 '이어가는 프롬프트' 한 토막**. 저장처는 `이어서.md` 또는 메모리.
- **`지식/`과 구분**: 그건 *영구 사업 지식*, 이건 *진행 중 작업 상태(WIP)*. (단순 압축만 필요하면 `/compact`.)
- **왜 명령어가 아니라 디폴트인가**: 비개발자는 토글을 칠 생각을 안 한다 → 기본 동작으로 둔다(트리거: 컨텍스트가 참 / "준비해줘").

### 모델 라우팅 (AI의 머리 — 기본 Luna)

- **정책**: **일이 돌아가는 행위는 전부 `gpt-5.6-luna`**. **`gpt-5.6-sol`은 AI 직원을 만들/뜯어고칠 때만**, **`gpt-5.6-terra`는 전략·기획과 되돌리기 어려운 판단**.
- **스킬 배치**: Sol = `ai-agent-maker`·`instruction-writer`·`workflow-builder` / Terra = `automation-finder`·`trouble-helper`(+`knowledge-keeper`의 반영 게이트) / Luna = 나머지 전부.
- **구현이 "지시"인 이유 (실측)**: Codex는 **SKILL.md 프론트매터에 `model`을 못 넣는다** — 허용 키가 `name·description·license·allowed-tools·metadata`뿐이고 그 외 키는 **스킬 로드 실패**로 떨어진다(codex 0.144.3 검증기). 그래서 모델은 메타데이터가 아니라 **본문 규칙 + 세션 모델 전환 요청(`/model`)**으로 건다.
- **전환 주체는 사장님**: 코치는 자기 모델을 못 바꾼다. 필요한 순간 **한 줄만** 부탁하고, 거절하면 현재 머리로 진행(강요·반복 금지).
- **굳히기(선택)**: `~/.codex/config.toml`의 `model = "gpt-5.6-luna"` 한 줄. 사장님 개인 설정이라 **확인 후, 없을 때만** 추가(`setup-helper`).
- **Luna의 제약(실측)**: 모델 카탈로그상 Sol·Terra는 `multi_agent_version=v2`인데 **Luna는 v1** — 보조 여럿을 동시에 부리는 방식이 약하다. 그래서 Luna 구간에선 철칙 8의 대안(직접 하되 결과는 파일·대화창엔 요약)을 타고, 갈래 많은 무거운 조사가 필요할 때만 Terra 요청.
- **심는 위치**: `templates/AGENTS.md`(학생 진입점) + 루트 `AGENTS.md` 철칙 12 + `ai-agent-maker`(정본 표) + 전 스킬 머리말 한 줄 + `instruction-writer`가 **만드는 직원 지침에 자동 주입**.

### 지식 → 기능 반영 게이트
- **문제**: `지식/`은 런타임에 읽혀 **자동 반영**되지만, 업무지침·업무절차는 **정적**이라 안 엮여 있다. 지식이 *규칙성 변화*면 매뉴얼에 박혀야 일관되게 지켜진다.
- **두 종류 구분**(근거: Anthropic Agent Skills = 정적 절차 / Memory = 사실): **단순 사실 = 데이터**(자동 반영, 손 안 댐) / **동작 규칙 = 행동**(매뉴얼 반영 필요).
- **루프**: 저장 후 **분류 게이트** → 규칙일 때만 "반영할까요?" → 영향 탐색 → **델타(한 섹션) 편집** 또는 새 직원 **제안만** → plain-language diff 재확인 → 반영.
- **가드레일**: ① 게이트 → over-triggering 방지 ② 델타 편집 → instruction drift 방지([ACE, arXiv 2510.04618]) ③ 새 직원 자동생성 금지 → capability sprawl 방지 ④ 데이터는 `지식/`에 두고 참조.
- **심는 위치**: `knowledge-keeper` 2.5단계. 실제 손질은 `instruction-writer`·`workflow-builder`·`ai-agent-maker`로 위임.
- **범위**: 세션 내 자동(저장 직후). 세션 간(메모장으로 직접 수정)은 추후 Hook으로 확장 가능.

---

## 6. Codex 이미지 생성

- Codex CLI **내장 `image_gen`**, 기본 모델 **gpt-image-2**. **API 키 불필요 · 로그인만.** 결과는 `~/.codex/generated_images/`.
- 자연어 "이런 컷 만들어줘"로 발동. 빌더가 상세페이지처럼 비주얼이 필요한 직원을 지을 때 이 기법을 끼운다.
- **외부 상품(1688) 재구성** = 원본 사진을 입력 참조로 넣어 형태·색·디테일을 유지하며 배경·연출·문구만 새로(상상 생성 아님).

---

## 7. 자동화 실행 메커니즘

- **예약(정해진 시각)**: **Codex 앱 내장 "예약됨"**(사이드바 → '채팅으로 만들기', 대화형). 비git 작업폴더에서도 그 폴더에서 실행. (구 `tools/codex-scheduler/`는 **CLI 전용 폴백으로 보존, 가르치지 않음**.)
- **외부 도구 연결**: `openchrome`(오픈소스 MCP, `openchrome-mcp`). 설치 — `codex mcp add openchrome -- npx -y openchrome-mcp@latest serve --auto-launch --visible`. 브라우저 자동화 쓸 때만 `setup-helper`가 그때 깐다.
- **안전 가드레일**: 무인 실행은 사람이 못 막으므로 **읽기·요약·초안만**, 결제·발송·삭제·등록·대량변경 금지. 작업폴더 `AGENTS.md` 철칙이 이 선을 지킨다.

### 구글 연결 (`google-connector`) — 왜 gws가 아니라 공식 플러그인인가 (전부 실측, 2026-08-12)

**결론**: 학생 기본 경로 = **Codex 공식 플러그인**(`gmail`·`google-drive`·`google-calendar` @openai-curated). `gws` CLI는 **승격 경로**(메인테이너·파워유저)로만.

- **결정타 — 7일 만료**: 개인이 만든 OAuth 앱은 'Testing' 상태라 **refresh token이 7일 뒤 만료**된다(구글 공식 문서). 즉 gws 경로로 세팅하면 학생은 **매주 재로그인**. 벗어나려면 Production 게시 + 검증이고, Gmail·Drive는 restricted scope라 연 단위 보안평가(CASA)까지 — 셀러가 할 수 있는 일이 아니다. 공식 플러그인은 **OpenAI의 검증된 앱**이라 이 문제가 없다.
- **OAuth 클라이언트 자동 생성 불가**: `gws` 소스에 `// (create_oauth_client removed due to IAP Admin APIs deprecation)`. 동의화면(brand)까지는 REST로 자동이지만 **클라이언트는 콘솔에서 사람이** 만들어 ID/Secret을 붙여넣어야 한다.
- **`gws auth setup`은 코치가 못 돌린다**: 전체화면 TUI 마법사(`setup_tui::SetupWizard`) — 파이프로 실행하면 **출력 없이 무한 대기**(실측).
- **gcloud 의존**: `auth setup`은 gcloud 필수. winget에 있음(`Google.CloudSDK`)이나 설치 중 **UAC 창**, 설치 직후 **같은 터미널에선 PATH 미반영**(재시작 필요).
- **스코프 25개 상한**: 미검증 앱은 ~25개. `recommended` 프리셋(85개+)은 **실패**한다 → `gws auth login -s gmail,drive,sheets`처럼 역산해서 고른다.
- **플러그인 쪽 실측**: `codex plugin add`는 코치가 실행 가능. 하지만 **설치만으론 도구가 하나도 안 생긴다** — 앱 UI의 **Connect(계정 연결)**가 있어야 하고 **CLI 명령이 없다**. 연결 후 재시작 필요. 시트는 별도 플러그인이 아니라 `google-drive`에 포함.
- **미확인 하나**: 커넥터 `send_email`의 **첨부 지원 여부**(플러그인 문서엔 첨부 언급 없음, `forward_emails`만 원본 첨부 보존). 그래서 스킬은 이 사실을 단정하지 않고 **런타임 자가 점검**으로 처리한다 — 본인에게 첨부 시험 발송 → 실패 시 **드라이브 업로드 후 링크**로 자동 우회 → 그것도 막히면 승격 경로. (`gws`는 `gmail +send --attach`로 첨부가 되는 게 소스로 확인됨.)
- **안전선**: 비번은 코치가 안 만짐(구글 로그인은 사장님 1회) / **권한 '허용' 최종 클릭은 사장님** / 첫 발송은 **본인에게만**.
- **공통 한계(정직)**: 예약·반응은 **PC와 Codex가 켜져 있는 동안만** 발동한다.

---

## 8. 환경 현황

| 도구 | 상태 |
|---|---|
| Codex | 0.144.3, 로그인됨. 모델 카탈로그: **gpt-5.6-sol / -terra / -luna**(+구 gpt-5.5·5.4). 라우팅 정책은 5절 '모델 라우팅'. **데스크톱 앱** 실측 — 스킬·플러그인·작업폴더 `AGENTS.md`·`image_gen`·예약 "예약됨"·리모트 컨트롤. 예약은 앱 내장 "예약됨"(codex-scheduler는 CLI 폴백·미사용). |
| openchrome | `openchrome-mcp`(npm, 오픈소스). 브라우저 자동화용, 필요 시 설치. |

---

## 9. 강의 덱

- 형식: **slides-grab**, `lecture/decks/ai-il/`, **71장**.
- 구성: 오프닝 → PART 1 사고방식(부품 6장=Cron·Hook·Subagent·MCP·Tool·Skill/Workflow는 부록 termpage와 중복+"외우지 마" 표지와 모순이라 **제거(A안)**, 임팩트 statement 1장이 요약·다리 / 판단②(멈춤 버튼) 뒤엔 **'AI가 스스로 멈추는 순간' 대화 컷**으로 추상 불릿 연속을 끊음) → PART 2 "직원을 만들어 일을 시킨다"(A~G, G=직접 짓기 / 표지 부제로 **PART 1의 4빈칸↔카테고리 다리** / **D 연결·E 브라우저는 카드 뒤에 실제 대화 데모 1장씩** — "말로 설명"이 아니라 오간 대화로 보여줌) → PART 3 준비·쓰기(**Desktop 중심**: 설치=**복붙 3줄**, 권한 **"나 대신 승인"**, 부르는 법·명령어, 이미지·예약됨·폰 리모트까지 **실제 화면 walkthrough**) → 부록 용어 → Q&A → "Codex한테 물어보세요".
- **복사 버튼**: 명령어 슬라이드는 `CMD()` 헬퍼로 오른쪽 "복사"(뷰어 클릭 복사, PDF/PNG는 정적 표시).
- **원칙(개정)**: 추상적 설명만으론 강의가 저퀄이 된다 — **구체 스크린샷 walkthrough와 실제 대화 데모가 정본**이다. 설치·권한·예약·리모트·이미지는 슬라이드에 **실제 화면으로** 싣고(학생이 혼자 따라 하는 레퍼런스), 기능 소개도 quip 한 줄보다 **오간 대화 컷**으로 보여준다. ※ 구 원칙("쉬운 건 강사 라이브 데모, 슬라이드엔 복붙만")은 **폐기** — 그게 강의가 추상적이 되던 원인이었음.
- 빌드 파이프라인: `python decks/ai-il/build.py` → `slides-grab validate` → `build-viewer`(viewer.html) → (선택) `pdf`. PNG는 별도.

---

## 10. 배포 (Release)

배포 경로는 둘. **둘 다 `git push`만 하면 자동 반영된다.**

### A. 코치 스킬(플러그인) → 마켓플레이스
- `plugins/ai-employee-coach/skills/` 또는 `plugin.json` 수정 → 커밋 → `git push`.
- 학생은 `codex plugin marketplace upgrade`로 갱신. 큰 변경 땐 `plugin.json`의 `version`을 올린다.
- 설치(학생): `codex plugin marketplace add rubydatalab/ai-project-coach` → `codex plugin add ai-employee-coach@ai-project-coach`.

### B. 강의 덱 → GitHub Pages (.io)
- **사이트: https://rubydatalab.github.io/ai-project-coach/** (루트 `index.html` → `lecture/decks/ai-il/viewer.html` 리다이렉트).
- 슬라이드(`build.py`) 수정 시 **반드시 이 순서로**:
  1. `cd lecture && python decks/ai-il/build.py` — `slide-*.html` 재생성
  2. `npx slides-grab build-viewer --slides-dir decks/ai-il` — **`viewer.html` 재생성(Pages가 서빙하는 파일이라 필수)**
  2.5. `python decks/ai-il/patch-viewer.py` — 뷰어 iframe sandbox에 `allow-scripts`·`allow-popups` 추가(복사 버튼·다운로드 링크가 막히지 않게, 2 돌릴 때마다 필수)
  3. 커밋 → `git push`
- Pages(main 브랜치 루트)가 자동 재빌드 → **1~2분 뒤 .io 반영**.
- `viewer.html`은 git 추적(Pages용). `*.pdf`·`out-png/`·`node_modules/`는 gitignore.

### 공통
- 푸시 전 비밀키·비번 스캔(없어야 함). 첫 배포는 `gh repo create --public --source . --push`, Pages 활성화는 `gh api -X POST repos/<owner>/<repo>/pages -f source[branch]=main -f source[path]=/`(한 번만).
