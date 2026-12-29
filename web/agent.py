"""Chat with the tutor: runs an AI coding agent in the project folder.

The tutor's method and the first run live in the project's skills; this file
only passes messages. Each agent uses the learner's own sign-in: no keys are
kept here. Agents may read the project and write only to users/ and prompts/;
the limits are set in the classes below, in the way each agent supports.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

WRITABLE = ("users", "prompts")
TIMEOUT = 15 * 60
PAGE_NOTE = """The learner talks to you through the project's web page, not a terminal or an editor.
- Lessons and exercises you save to files appear on the page by themselves. The learner types answers into fields on the page (the page writes them after the arrows in the file) and presses the check button in the task (the page note gives its name). Describe it this way, without file paths, folder trees, arrows or slash commands.
- You can change files only in users/ and prompts/, and not with shell commands. Folders appear when you write the first file into them: do not mention empty folders.
- Write only what the learner needs. Never mention your own steps, before or between them: reading files, checking the profile, skills, setup, what is missing. Work silently and start with the answer itself.
- Ask questions as plain text in your reply. When you ask one question that has a short list of possible answers (a level, yes or no), end the reply with the line [options: first | second | third]: the page shows them as buttons, and a click sends the text of the button. Give every option there, in the learner's language, together with its explanation if it needs one (first — what it means), and leave the list out of the text. No options for open questions, tests and exercises.
- If the language has an informal form of address, use it, like the page does, in chat and in files, unless the profile says otherwise.
- A message may end with a [page: ...] note added by the page: it says what the learner has open. Do not mention it."""


def newest(paths):
    """The highest version among the copies that can be run."""
    found = []
    for path in paths:
        if path.is_file() and os.access(path, os.X_OK):
            version = re.findall(r"(\d+)\.(\d+)\.(\d+)", str(path))
            found.append(([int(n) for n in version[-1]] if version else [0], str(path)))
    return max(found)[1] if found else None


def locate(*names):
    """A command by name: a program started by double-click has a short PATH."""
    home = Path.home()
    folders = [os.environ.get("PATH", ""), home / ".local/bin", home / ".npm-global/bin",
               "/opt/homebrew/bin", "/usr/local/bin"]
    if os.environ.get("APPDATA"):
        folders.append(Path(os.environ["APPDATA"]) / "npm")
    path = os.pathsep.join(str(f) for f in folders if str(f))
    return next((found for found in (shutil.which(n, path=path) for n in names) if found), None)


def unwrap(binary):
    """npm on Windows installs .cmd files, which spoil quotes in arguments:
    start the program they point to instead."""
    if not binary.lower().endswith((".cmd", ".bat")):
        return [binary]
    text = Path(binary).read_text(encoding="utf-8", errors="replace")
    inner = re.findall(r'"%(?:~dp0|dp0%)\\?([^"%]*node_modules[^"%]+)"', text)
    if not inner:
        return [binary]
    program = str(Path(binary).parent / inner[-1].replace("\\", os.sep))
    return [program] if program.lower().endswith(".exe") else [locate("node") or "node", program]


class Agent:
    """How to start one agent and read its output. Text goes in through stdin
    or a file, never as an argument."""
    id = name = url = ""
    commands = ()

    def find(self):
        return locate(*self.commands)

    def command(self, run, session):
        """Arguments after the program name."""
        raise NotImplementedError

    def stdin(self, prompt):
        return prompt

    def first(self, prompt):
        return f"[Instructions from the page]\n{PAGE_NOTE}\n\n[Message from the learner]\n{prompt}"

    def handle(self, event, run):
        raise NotImplementedError


class Claude(Agent):
    id, name, url = "claude", "Claude Code", "https://claude.com/claude-code"

    def find(self):
        """The claude command, else the copy in the Claude app or an editor extension."""
        home = Path.home()
        app = home / "Library/Application Support/Claude/claude-code"
        return (locate("claude")
                or newest([*app.glob("*/claude"), *app.glob("**/claude.app/Contents/MacOS/claude")])
                or newest(path for editor in EDITORS for path in (home / editor / "extensions").glob(
                    "anthropic.claude-code-*/resources/native-binary/claude*")))

    def first(self, prompt):
        return prompt   # the note is in the system prompt

    def command(self, run, session):
        allowed = ["Read(./**)", *(f"Edit(./{f}/**)" for f in WRITABLE),
                   "Skill(english-tutor)", "Skill(setup)"]
        return ["-p", "--output-format", "stream-json", "--verbose", "--include-partial-messages",
                "--tools", "Read,Edit,Write,Glob,Grep,Skill", "--allowedTools", *allowed,
                "--setting-sources", "project,local", "--strict-mcp-config",
                "--append-system-prompt", PAGE_NOTE, *(["--resume", session] if session else [])]

    def handle(self, event, run):
        kind = event.get("type")
        run.session(event.get("session_id"))
        if kind == "stream_event" and not event.get("parent_tool_use_id"):
            inner = event.get("event", {})
            if inner.get("type") == "content_block_start" and \
                    inner.get("content_block", {}).get("type") == "text":
                run.paragraph()
            delta = inner.get("delta", {})
            if delta.get("type") == "text_delta":
                run.text(delta.get("text", ""))
        elif kind == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    run.tool(block.get("name", ""), block.get("input", {}).get("file_path"))
        elif kind == "result":
            run.finish(event.get("is_error") and (event.get("result") or event.get("subtype") or "error"))


class Codex(Agent):
    id, name, url = "codex", "Codex", "https://developers.openai.com/codex"

    def find(self):
        home = Path.home()
        apps = [Path(f"/Applications/{a}.app/Contents/Resources/{sub}") for a in ("Codex", "ChatGPT")
                for sub in ("codex", "codex-cli/bin/codex")]
        return (locate("codex") or newest(apps)
                or newest(path for editor in EDITORS for path in (home / editor / "extensions").glob(
                    "openai.chatgpt-*/bin/*/codex*")))

    def command(self, run, session):
        # The sandbox limits shell commands too: no network, writing only to the two folders.
        real = Path(run.program[-1]).resolve()
        own = next((p for p in real.parents if p.name == "@openai"), real.parent)
        run.program[-1] = str(real)
        quote = json.dumps
        inside = ", ".join(['"." = "read"', *(f'{quote(f)} = "write"' for f in WRITABLE)])
        files = f'{{":minimal" = "read", {quote(str(own))} = "read", ":workspace_roots" = {{{inside}}}}}'
        options = ["--json", "--ignore-user-config", "--skip-git-repo-check",
                   "-c", 'default_permissions="tutor"', "-c", f"permissions.tutor.filesystem={files}",
                   "-c", 'approval_policy="never"']
        return ["exec", *(["resume", *options, session] if session else options), "-"]

    def handle(self, event, run):
        kind, item = event.get("type"), event.get("item") or {}
        run.session(event.get("thread_id"))
        if kind == "item.completed" and item.get("type") == "agent_message":
            run.message(item.get("text", ""))
        elif item.get("type") == "file_change":
            for change in item.get("changes") or []:
                run.tool("edit", change.get("path"))
        elif item.get("type") == "command_execution":
            run.tool("shell")
        elif kind == "turn.completed":
            run.finish()
        elif kind == "turn.failed":
            run.finish((event.get("error") or {}).get("message") or "error")


class Antigravity(Agent):
    id, name, url = "antigravity", "Antigravity", "https://antigravity.google"
    commands = ("agy",)

    def command(self, run, session):
        # Files in the project may be written by default, so everything else in it is denied by name.
        root = run.root
        rest = sorted(p for p in root.iterdir() if p.name not in WRITABLE)
        settings = {"agentMode": "", "permissions": {
            "allow": [f"read_file({root})", *(f"write_file({root / f})" for f in WRITABLE)],
            "deny": ["command(*)", "mcp(*)", "read_url(*)", "execute_url(*)",
                     *(f"write_file({p})" for p in rest)]}}
        return ["--input-format", "stream-json", "--output-format", "stream-json",
                "--settings", json.dumps(settings), *(["--conversation", session] if session else [])]

    def stdin(self, prompt):
        return json.dumps({"event": "user", "message": {"content": prompt}}) + "\n"

    def handle(self, event, run):
        kind, step = event.get("event"), event.get("step_update") or {}
        run.session(event.get("conversation_id"))
        if kind == "init":
            mode = (event.get("init") or {}).get("permission_mode")
            if mode not in ("request-review", "strict"):
                run.finish(f"Antigravity started without file limits (mode: {mode}).")
                run.kill()
        elif step.get("step_type") == "agent_response" and step.get("text_delta"):
            if step.get("step_index") != run.step:
                run.step = step.get("step_index")
                run.paragraph()
            run.text(step["text_delta"])
        elif step.get("step_type") == "tool":
            parameters = (step.get("tool_info") or {}).get("parameters") or {}
            run.tool(step.get("tool_name", ""), parameters.get("Path"))
        elif kind == "result":
            result = event.get("result") or {}
            run.finish(result.get("status") != "SUCCESS" and (result.get("error") or "error"))


class Grok(Agent):
    """Cursor CLI and Grok are the same program with two names."""
    id, name, url = "grok", "Cursor / Grok", "https://cursor.com/cli"
    commands = ("grok", "cursor-agent")

    def command(self, run, session):
        # A denied file is reported to the agent; one that is only not allowed ends the run.
        rest = sorted(p for p in run.root.iterdir() if p.name not in WRITABLE)
        deny = [f"Edit(./{p.name}/**)" if p.is_dir() else f"Edit(./{p.name})" for p in rest]
        rules = [*(x for f in WRITABLE for x in ("--allow", f"Edit(./{f}/**)")),
                 *(x for rule in deny for x in ("--deny", rule))]
        return ["--prompt-file", run.file(run.prompt), "--output-format", "stream-json",
                "--permission-mode", "dontAsk", "--tools", "Read,Edit,Write,Glob,Grep,Skill",
                "--allow", "Read(./**)", *rules, "--no-subagents", "--disable-web-search", "--no-memory",
                *(["--resume", session] if session else [])]

    def stdin(self, prompt):
        return ""

    def handle(self, event, run):
        kind = event.get("type")
        run.session(event.get("session_id"))
        if kind == "assistant":
            text = "".join(b.get("text", "") for b in event.get("message", {}).get("content", [])
                           if b.get("type") == "text")
            if text:
                run.message(text)
        elif kind == "tool_call" and event.get("subtype") == "started":
            function = (event.get("tool_call") or {}).get("function") or {}
            try:
                path = json.loads(function.get("arguments") or "{}").get("file_path")
            except (ValueError, AttributeError):
                path = ""
            run.tool(function.get("name", ""), path)
        elif kind == "result":
            run.finish(event.get("is_error") and (event.get("result") or "error"))


class Gemini(Agent):
    id, name, url = "gemini", "Gemini CLI", "https://geminicli.com"
    commands = ("gemini",)

    def command(self, run, session):
        root = "[/\\\\]+".join(re.escape(part).replace("\\ ", " ") for part in re.split(r"[/\\]+", str(run.root)))
        inside = rf'"file_path":"(?:{root}[/\\]+|\./)?(?:{"|".join(WRITABLE)})[/\\]'
        write, read = '["write_file", "replace"]', \
            '["read_file", "read_many_files", "list_directory", "glob", "grep_search", "activate_skill"]'
        rules = [("*", "deny", 1, ""), (read, "allow", 10, ""), (write, "allow", 10, inside),
                 (write, "deny", 20, r'"file_path":"[^"]*\.\.')]
        policy = "".join(
            f"[[rule]]\ntoolName = {tool if tool != '*' else json.dumps(tool)}\n"
            f'decision = "{decision}"\npriority = {priority}\n'
            + (f"argsPattern = \'\'\'{pattern}\'\'\'\n" if pattern else "") + "\n"
            for tool, decision, priority, pattern in rules)
        return ["--output-format", "stream-json", "--skip-trust", "--approval-mode", "default",
                "--admin-policy", run.file(policy, ".toml"), *(["--resume", session] if session else [])]

    def handle(self, event, run):
        kind = event.get("type")
        if kind == "init":
            run.session(event.get("session_id"))
        elif kind == "message" and event.get("role") == "assistant":
            if run.step != "text":
                run.step = "text"
                run.paragraph()
            run.text(event.get("content", ""))
        elif kind == "tool_use":
            run.step = "tool"
            run.tool(event.get("tool_name", ""), (event.get("parameters") or {}).get("file_path"))
        elif kind == "result":
            run.finish(event.get("status") != "success" and
                       ((event.get("error") or {}).get("message") or "error"))


EDITORS = (".vscode", ".vscode-insiders", ".cursor", ".windsurf")
AGENTS = [Claude(), Codex(), Antigravity(), Grok(), Gemini()]


def error_kind(text):
    low = text.lower()
    if re.search(r"log ?in|authenticat|unauthorized|oauth|api key", low):
        return "login"
    if re.search(r"limit|quota|overloaded", low):
        return "limit"
    return "failed"


class Busy(Exception):
    pass


class Run:
    """One answer: what the agents report while they work."""

    def __init__(self, chat, agent, binary, prompt, reply):
        self.chat, self.agent, self.reply = chat, agent, reply
        self.root, self.lock, self.kill = chat.root, chat.lock, chat.kill
        self.program = unwrap(binary)
        self.prompt = prompt
        self.files = []
        self.step, self.last = None, ""
        self.finished, self.failed = False, ""

    def file(self, text, suffix=".txt"):
        fd, path = tempfile.mkstemp(prefix="tutor-", suffix=suffix)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        self.files.append(path)
        return path

    def session(self, value):
        if value:
            self.chat.session = value

    def paragraph(self):
        with self.lock:
            if self.reply["text"]:
                self.reply["text"] = self.reply["text"].rstrip("\n") + "\n\n"

    def message(self, value):
        """A whole message. Only the last one is shown: the earlier ones say
        what the agent is going to do."""
        self.last = value

    def text(self, value):
        with self.lock:
            self.reply["text"] += value if self.reply["text"] else value.lstrip()
            self.chat.activity = "answer"

    def tool(self, name, path=""):
        writes = re.search(r"write|edit|replace", name, re.I)
        with self.lock:
            self.chat.activity = "read" if not writes else next(
                (k for k in ("lessons", "exercises", "profile", "progress") if k in str(path or "")), "write")

    def finish(self, error=""):
        self.finished = True
        if self.last:
            with self.lock:
                self.reply["text"] = self.last
        self.failed = self.failed or str(error or "")


class Chat:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.lock = threading.Lock()
        self.proc = None
        self.found, self.looked = {}, 0
        self.agent = ""
        self.clear()

    def clear(self):
        self.session = None
        self.messages = []
        self.running = False
        self.stopped = False
        self.activity = ""
        self.checking = ""

    def available(self):
        """Installed agents; the page asks often, so the answer is kept for a while."""
        if not self.looked or time.monotonic() - self.looked > 10:
            self.found = {a.id: (a, binary) for a in AGENTS for binary in [a.find()] if binary}
            self.looked = time.monotonic()
        return self.found

    def state(self):
        found = self.available()
        with self.lock:
            return {"agents": [{"id": i, "name": a.name, "url": a.url} for i, (a, _) in found.items()],
                    "known": [{"name": a.name, "url": a.url} for a in AGENTS],
                    "agent": self.agent if self.messages else "", "running": self.running,
                    "activity": self.activity, "checking": self.checking,
                    "messages": [dict(m) for m in self.messages]}

    def reset(self):
        with self.lock:
            if self.running:
                raise Busy
            self.clear()

    def stop(self):
        with self.lock:
            if self.running:
                self.stopped = True
                self.kill()

    def kill(self):
        proc = self.proc
        if proc and proc.poll() is None:
            if sys.platform == "win32":   # with everything the agent has started
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True,
                               creationflags=subprocess.CREATE_NO_WINDOW)
                return
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except (AttributeError, ProcessLookupError, PermissionError):
                proc.kill()

    def send(self, text, note="", checking="", agent=""):
        found = self.available()
        with self.lock:
            if self.running:
                raise Busy
            chosen = next((a for a in (agent, self.agent, *found) if a in found), "")
            if chosen != self.agent:
                self.agent, self.session = chosen, None
            earlier = "" if self.session else self.transcript()
            self.messages.append({"role": "user", "text": text})
            reply = {"role": "agent", "agent": found[chosen][0].name if chosen else "",
                     "text": "", "files": [], "error": ""}
            self.messages.append(reply)
            if not chosen:
                reply["error"] = "missing"
                return
            self.running, self.stopped = True, False
            self.activity, self.checking = "", checking
            started = self.session
        prompt = earlier + text + (f"\n\n[page: {note}]" if note else "")
        helper, binary = found[chosen]
        threading.Thread(target=self.run, args=(helper, binary, helper.first(prompt) if not started
                                                else prompt, reply), daemon=True).start()

    def transcript(self):
        """The conversation so far, for an agent that has not taken part in it."""
        said = [f"{'Learner' if m['role'] == 'user' else 'Tutor'}: {m['text']}"
                for m in self.messages if m["text"]]
        if not said:
            return ""
        return ("[Conversation so far. You are the tutor: continue it, do not greet again or mention "
                "the change]\n" + "\n\n".join(said)[-20_000:] + "\n\n[New message]\n")

    def snapshot(self):
        result = {}
        for folder in WRITABLE:
            for path in (self.root / folder).rglob("*.md"):
                try:
                    result[path.relative_to(self.root).as_posix()] = path.read_bytes()
                except OSError:
                    pass
        return result

    def run(self, agent, binary, prompt, reply):
        noise, failed, before, timer, run = [], "", {}, None, None
        try:
            before = self.snapshot()
            run = Run(self, agent, binary, prompt, reply)
            arguments = agent.command(run, self.session)
            env = {k: v for k, v in os.environ.items()
                   if k != "CLAUDECODE" and not k.startswith("CLAUDE_CODE_")}
            env["PATH"] = os.pathsep.join([str(Path(binary).parent), env.get("PATH", "")])
            hidden = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
            with self.lock:
                self.proc = subprocess.Popen(
                    run.program + arguments, cwd=self.root, env=env, stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    encoding="utf-8", errors="replace", start_new_session=True, **hidden)
                if self.stopped:
                    self.kill()
            timer = threading.Timer(TIMEOUT, self.kill)
            timer.start()
            try:
                self.proc.stdin.write(agent.stdin(prompt))
                self.proc.stdin.close()
            except (BrokenPipeError, OSError):
                pass
            for line in self.proc.stdout:
                try:
                    event = json.loads(line)
                except ValueError:
                    noise = (noise + [line.strip()])[-5:]
                    continue
                if isinstance(event, dict):
                    agent.handle(event, run)
            self.proc.wait()
            failed = run.failed
            if not run.finished or not (failed or reply["text"].strip()):
                failed = failed or " ".join(noise) or "The agent stopped without an answer."
        except Exception as error:   # the page must hear about any failure
            failed = str(error) or type(error).__name__
        finally:
            if timer:
                timer.cancel()
            for path in run.files if run else []:
                try:
                    os.unlink(path)
                except OSError:
                    pass
            after = self.snapshot()
            with self.lock:
                reply["files"] = [{"path": p, "new": p not in before}
                                  for p in sorted(after) if after[p] != before.get(p)]
                if self.stopped:
                    reply["error"] = "stopped"
                elif failed:
                    reply["error"], reply["detail"] = error_kind(failed), failed[:300]
                self.running, self.activity, self.checking, self.proc = False, "", "", None
