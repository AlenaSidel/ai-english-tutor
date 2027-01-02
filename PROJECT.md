# How the project is built

For AI agents and anyone who wants to look inside. How to start studying is in [`README.md`](README.md).

## Structure

```
.
├── AGENTS.md                         # rules for any agent in this folder
├── README.md                         # for learners: what it is and how to start
├── README.*.md                       # translations: ru, es, pt-BR, zh-CN, ja, ko
├── PROJECT.md                        # this file
├── CLAUDE.md                         # loads AGENTS.md and PROJECT.md for Claude Code
├── GEMINI.md                         # the same for Gemini CLI
├── .agents/skills/
│   ├── english-tutor/SKILL.md        # the tutor's method (no personal data)
│   └── setup/SKILL.md                # first run: creating the learner's folder
├── .claude/skills                    # link to .agents/skills (for Claude Code)
├── templates/                        # blank templates for personal files, lessons and exercises
│   └── pictures/                     # sample diagrams and pictures: style and ready parts
├── prompts/
│   ├── en.md                         # requests that work well with the tutor
│   └── <code>.md                     # the same in the learner's language, created by setup (not tracked by git)
├── English.*                         # opens the web page: English.app (macOS), English.bat (Windows)
├── web/                              # the web page: lessons, practice, exercises, chat
├── LICENSE                           # MIT license
└── users/                            # learners' personal folders (not tracked by git)
    └── <name>/
        ├── profile.md                # profile: language, level, goals, profession
        ├── english-progress.md       # progress log: mistakes, topics, revision
        ├── useful-phrases.md         # useful phrases picked up along the way
        ├── materials/                # materials.md (books, sites, podcasts), poems and other study files
        ├── lessons/                  # theory built from the profile, one file per lesson
        ├── images/                   # diagrams and pictures for the lessons (SVG)
        └── exercises/                # exercises for the lessons, answers and reviews
```

## File formats

Samples of all files are in `templates/`. The templates are in English; the labels (headings, table headers, instructions) in the learner's files, lessons and exercises are in English too. The native language is only a support in explanations, and the higher the level, the less of it there is.

**Lessons and exercises.** A lesson file and its exercise file share the same name: `YYYY-MM-DD-<topic>.md`, for example `users/<name>/lessons/2026-11-18-interview-templates.md` and `users/<name>/exercises/2026-11-18-interview-templates.md`. They link to each other.

- Lesson (`templates/lesson.md`) — theory: explanation, patterns, examples. Lessons are built from your profile, with examples from your profession and experience.
- Exercises (`templates/exercise.md`) — tasks with a link to the lesson, including typical mistakes to find and correct. Each item is followed by a `→` line for your answer. At the end there is a review section (its heading is set in the profile), filled in after checking.
- Revision without new theory — only an exercise file with the topic `revision`.

**`english-progress.md`** — sections: current priorities, vocabulary and phrases, grammar, recurring errors, what to revise, what you already get right. It also links to lessons and exercises.

**`useful-phrases.md`** — tables by topic: phrase, translation, when to use it.

**`materials/materials.md`** — tables by skill: material, level, what it is about.

**`prompts/en.md`** — example requests; tables by section: prompt, what it does, when to use it. Only the English version is in the repository. During setup the agent translates it into the learner's language as `prompts/<code>.md` (ISO 639-1 code, e.g. `ru.md`); these files stay local. Saved prompts are added to every version.

## Supported agents

| Agent | Instructions | Skills | First run |
|---|---|---|---|
| [Claude Code](https://claude.com/claude-code) | `CLAUDE.md` → `AGENTS.md`, `PROJECT.md` | `.claude/skills/` (link) | `/setup` |
| [Codex](https://developers.openai.com/codex) | `AGENTS.md` | `.agents/skills/` | `$setup` |
| [Cursor](https://cursor.com) | `AGENTS.md` | `.claude/skills/` and `.agents/skills/` | `/setup` in Agent chat |
| [OpenCode](https://opencode.ai) | `AGENTS.md` | `.claude/skills/` and `.agents/skills/` | `@setup` |
| [Antigravity CLI](https://antigravity.google/docs/getting-started) (`agy`) | `AGENTS.md` and `GEMINI.md` | `.agents/skills/` | `/setup` |
| [Gemini CLI](https://geminicli.com) | `GEMINI.md` → `AGENTS.md`, `PROJECT.md` | `.agents/skills/` | no command |

Tested with Claude Code and Codex, and on the web page also with Antigravity and Cursor / Grok; the other agents are described from their documentation.

In every agent you can simply write "Let's start" for the first run. `.claude/skills/` is a link to `.agents/skills/`, so the skill files are the same. If an agent does not discover the skills, it opens them via the paths in `AGENTS.md`.

- **Claude Code:** does not read `AGENTS.md` or `.agents/skills/` on its own, hence `CLAUDE.md`: it loads `AGENTS.md` and `PROJECT.md` via `@`. Skills are picked up from `.claude/skills/` automatically: the agent activates them by description, and each skill is also available as a slash command (`/setup`, `/english-tutor`).
- **Cursor:** study in Agent chat — in other modes rules and skills are not guaranteed. Cursor sees each skill twice. If this causes problems (skills appear twice in the `/` list, the wrong one fires), delete the `.claude/skills` link: Claude Code will find the skills via the paths in `AGENTS.md`. Do not delete `.agents/skills/`: it holds the actual skill files.
- **Gemini CLI:** since 18 June 2026 replaced by Antigravity CLI for the free tier and Google AI Pro / Ultra subscriptions; still works with a paid API key or an enterprise license. Asks for permission before loading a skill.
