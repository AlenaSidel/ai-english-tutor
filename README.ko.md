# English Tutor

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어**

AI 에이전트([Claude Code](https://claude.com/claude-code), Codex 등) 안에서 동작하는 개인 영어 튜터입니다. 수업을 만들고, 연습 문제를 파일로 내고, 답을 첨삭하고, 실수를 기록하고, 복습할 때를 알려 줍니다.

## 시작하기

1. 다음 에이전트 중 하나를 설치하고 로그인합니다: [Claude Code](https://claude.com/claude-code), [Codex](https://developers.openai.com/codex), [Antigravity](https://antigravity.google), [Cursor / Grok](https://cursor.com/cli) 또는 [Gemini CLI](https://geminicli.com).
2. 에이전트에게 이렇게 부탁합니다: "Python 3가 없으면 설치해 줘".
3. 저장소를 클론합니다.
4. Finder(macOS) 또는 파일 탐색기(Windows)에서 프로젝트 폴더를 열고 `English.app`(macOS) 또는 `English.bat`(Windows)을 더블클릭합니다. 페이지가 브라우저에서 열립니다.
5. **Get started**를 누르고 몇 가지 질문에 답합니다. 그러면 튜터가 첫 수업을 만들자고 제안합니다.
6. 평소 사용하는 에이전트 앱에서도 튜터를 시작할 수 있습니다. 앱을 열고 프로젝트 폴더를 연결한 다음 "시작하자"라고 씁니다.
7. 에이전트와의 채팅을 지원하는 코드 편집기(예: VS Code)에서도 튜터를 사용할 수 있습니다. 편집기와 에이전트 확장 프로그램을 설치하고 프로젝트 폴더를 연 다음 채팅에 "시작하자"라고 씁니다.

컴퓨터를 다시 시작한 뒤에는 `English.app` 또는 `English.bat`을 한 번 더 더블클릭하세요. 에이전트가 여러 개 있으면 채팅 상단에서 선택하세요.

**페이지 없이 터미널에서:**

1. 프로젝트 폴더에서 터미널을 엽니다.
   - macOS: Finder에서 폴더를 오른쪽 클릭하고 **서비스** → **폴더에서 새로운 터미널 열기** 를 선택합니다.
   - Windows: 파일 탐색기에서 폴더를 오른쪽 클릭하고 **터미널에서 열기** 를 선택합니다.
2. 에이전트 명령어를 입력하고 Enter를 누릅니다: `claude`, `codex`, `agy`(Antigravity), `grok` 또는 `cursor-agent`(Cursor / Grok), `gemini`. 명령어를 찾을 수 없으면 에이전트의 터미널 버전을 설치하세요.
3. "시작하자"라고 씁니다. 에이전트가 몇 가지(언어, 수준, 목표, 직업)를 물어본 뒤 템플릿으로 내 폴더 `users/<이름>/`을 만듭니다.
4. 공부를 시작하세요. 요청 예시는 [`prompts/en.md`](prompts/en.md)에, 설정 후에는 내 언어로 된 `prompts/<언어코드>.md`에도 있습니다.

학습자 폴더가 없으면 첫 요청 때 에이전트가 설정을 제안합니다.

**에이전트 없이 직접:** `users/<이름>/` 폴더를 만들고 `templates/profile.md`를 복사한 다음, `<!-- … -->` 주석 자리에 내용을 채웁니다. 나머지 파일은 첫 수업에서 에이전트가 만듭니다.

```bash
mkdir -p users/anna && cp templates/profile.md users/anna/
```

## 사용 방법

1. 에이전트에게 요청을 보냅니다. 예: "면접에서 쓸 표현을 배우고 싶어요", "첨삭해 줘: …", "예전 단어 복습하자". 모국어로 써도 됩니다.
2. 에이전트가 수업과 연습 문제를 만듭니다. 둘 다 페이지에 나타납니다.
3. 페이지의 입력란에 답을 씁니다.
4. **Check my answers**를 누르면 에이전트가 해설을 쓰고 학습 기록을 업데이트합니다.

모든 내용은 내 컴퓨터의 `users/<이름>/` 폴더에 파일로 저장됩니다. 웹 페이지를 열지 않고 공부할 수도 있습니다. 연습 문제 파일(같은 폴더의 `exercises/<날짜>-<주제>.md`)의 화살표 `→` 뒤에 답을 쓰고 에이전트에게 "첨삭해 줘"라고 보내세요.

이 폴더에서 에이전트는 영어만 가르칩니다. 영어와 관계없는 요청을 받으면, 잠깐 쉬었다가 나중에 다시 공부하거나 같은 주제로 영어 대화를 해 보자고 부드럽게 제안합니다. 규칙은 [`AGENTS.md`](AGENTS.md)의 "English only" 섹션에 있습니다.

모드는 두 가지입니다: **일반 영어**(일상 주제)와 **비즈니스 영어**(취업 면접, 고객 미팅, 영어로 일하기).

## 개인 설정

개인 데이터는 모두 `users/<이름>/` 폴더, 주로 `profile.md`에 있습니다. 수준, 목표, 설명 언어를 바꾸고 싶으면 프로필을 고치거나 에이전트에게 부탁하세요. skills는 고칠 필요가 없습니다.

`users/` 폴더는 `.gitignore`에 들어 있어서, 수업, 답, 학습 기록이 저장소에 들어가지 않습니다.

프로젝트 구성(폴더, 파일 형식, 지원 에이전트): [`PROJECT.md`](PROJECT.md)(영어).

## 라이선스

[MIT](LICENSE)
