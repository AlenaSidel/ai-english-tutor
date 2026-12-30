# English Tutor

**English** · [Русский](README.ru.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

A personal English tutor built on an AI coding agent ([Claude Code](https://claude.com/claude-code), Codex and others). The agent gives lessons, sets exercises in files, checks your answers, tracks your mistakes and reminds you to revise.

## Getting started

1. Install one of these agents and sign in to it: [Claude Code](https://claude.com/claude-code), [Codex](https://developers.openai.com/codex), [Antigravity](https://antigravity.google), [Cursor / Grok](https://cursor.com/cli) or [Gemini CLI](https://geminicli.com).
2. Ask it: "Install Python 3 if it is missing".
3. Clone the repository.
4. Open the project folder in Finder (macOS) or File Explorer (Windows) and double-click `English.app` (macOS) or `English.bat` (Windows). The page opens in your browser.
5. Press **Get started** and answer a few questions. The tutor will then offer to create your first lesson.
6. You can also start the tutor in the agent app you are used to. Open the app, connect the project folder and write "Let's start".
7. You can also work with the tutor in a code editor, such as VS Code, if it supports chat with agents. Install the editor and your agent's extension, open the project folder and write "Let's start" in the chat.

After restarting the computer, double-click `English.app` or `English.bat` again. If you have several agents, choose one at the top of the chat.

**In the terminal, without the page:**

1. Open a terminal in the project folder.
   - macOS: right-click the folder in Finder and choose **Services** → **New Terminal at Folder**.
   - Windows: right-click the folder in File Explorer and choose **Open in Terminal**.
2. Type your agent's command and press Enter: `claude`, `codex`, `agy` (Antigravity), `grok` or `cursor-agent` (Cursor / Grok), `gemini`. If the command is not found, install the terminal version of the agent.
3. Write "Let's start". The agent will ask a few questions — language, level, goals, profession — and create your folder `users/<name>/` from the templates.
4. Start studying. Example requests are in [`prompts/en.md`](prompts/en.md) and, after setup, in your language in `prompts/<code>.md`.

If there is no learner folder, the agent will offer setup on your first request.

**Manually, without the agent:** create a folder `users/<name>/`, copy `templates/profile.md` into it and fill in the fields in place of the `<!-- … -->` comments. The agent will create the other files during the first session.

```bash
mkdir -p users/anna && cp templates/profile.md users/anna/
```

## How it works

1. You send the agent a request: "I want to learn some phrases for job interviews", "check: …", "let's revise old words". You can write in your native language.
2. The agent creates a lesson and exercises. They appear on the page.
3. You type your answers into the fields on the page.
4. You press **Check my answers** — the agent adds a review and updates your progress log.

Everything is saved as files in the folder `users/<name>/` on your computer. You can also study without starting the web page: type your answers into the exercise file (`exercises/<date>-<topic>.md` in the same folder) after the `→` arrows and write "check" to the agent.

In this folder the agent works only on English. For off-topic requests it gently suggests taking a break and coming back to studying later, or discussing the same topic in English. The rules are in the "English only" section of [`AGENTS.md`](AGENTS.md).

There are two modes: **general English** (everyday topics) and **professional English** (job interviews, client meetings, working in English).

## Personalisation

All personal data is in your folder `users/<name>/`, mainly in `profile.md`. To change your level, goals or the language of explanations, edit the profile or ask the agent. You do not need to change the skills.

The `users/` folder is listed in `.gitignore`: your lessons, answers and progress will not end up in the repository.

How the project is built (folders, file formats, supported agents): [`PROJECT.md`](PROJECT.md).

## License

[MIT](LICENSE)
