#!/usr/bin/env python3
"""Local web page for the exercises. Run: python3 web/server.py

The Markdown files in users/<name>/ stay the only source of truth: the page
reads them and changes only the text after the answer arrows and the words
"more native language" in the profile.
The chat with the tutor is in agent.py. Listens on this computer only.
Needs no packages.
"""
import argparse
import json
import os
import re
import tempfile
import threading
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socketserver import TCPServer
from urllib.parse import parse_qs, urlparse
from urllib.request import urlopen

from agent import Busy, Chat

WEB = Path(__file__).resolve().parent
ARROW = re.compile(r"^(\s*→)(.*)$")
NUMBERED = re.compile(r"^\s*(\d+)[.)]\s+(.*)$")
H2 = re.compile(r"^##\s+\S")
LOCK = threading.Lock()
NATIVE = re.compile(r"^[-*]\s*Native language:\s*(\w[\w ]*)", re.M | re.I)
EXPLAIN = re.compile(r"^([-*]\s*Language of explanations:)([^\r\n]*)", re.M | re.I)
MORE = re.compile(r"[;,]?\s*more native language", re.I)
IMAGES = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp"}
FONTS = {p.name: p for p in (WEB / "fonts").glob("*.woff2")}


class Conflict(Exception):
    pass


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    """Replace the file in one step, so a crash cannot leave half of it."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.chmod(tmp, path.stat().st_mode & 0o777)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def review_start(lines, profile):
    """Line of the review heading: the one from the profile, else the last H2
    if there is nothing to answer after it."""
    headings = [i for i, line in enumerate(lines) if H2.match(line)]
    names = {n.strip() for n in re.findall(r"`(##\s[^`]+)`", profile)}
    for i in headings:
        if lines[i].strip() in names:
            return i
    if len(headings) > 1 and not any(ARROW.match(x) for x in lines[headings[-1]:]):
        return headings[-1]
    return len(lines)


def parse(text, profile=""):
    """Split an exercise file into blocks: text to show and items to answer."""
    lines = text.splitlines()
    end = review_start(lines, profile)
    blocks, buf, count = [], [], 0

    def flush():
        if any(line.strip() for line in buf):
            blocks.append({"type": "text", "md": "\n".join(buf).strip("\n")})
        buf.clear()

    i = 0
    while i < end:
        line = lines[i]
        arrow = ARROW.match(line)
        if arrow:
            # The task starts at the last numbered line, else after the heading.
            start = next((k for k in range(len(buf) - 1, -1, -1)
                          if NUMBERED.match(buf[k])), None)
            if start is None:
                start = next((k + 1 for k in range(len(buf) - 1, -1, -1)
                              if buf[k].startswith("#")), 0)
            task = buf[start:]
            del buf[start:]
            flush()
            number = NUMBERED.match(task[0]) if task else None
            if number:
                task = [number.group(2)] + task[1:]
            answer, last = [arrow.group(2).strip()], i
            while last + 1 < end:
                following = lines[last + 1]
                if (not following.strip() or following.startswith("#")
                        or ARROW.match(following) or NUMBERED.match(following)):
                    break
                answer.append(following.strip())
                last += 1
            blocks.append({
                "type": "item", "id": count,
                "number": int(number.group(1)) if number else None,
                "task": "\n".join(t.strip() for t in task).strip(),
                "answer": " ".join(a for a in answer if a),
                "lines": [i, last],
            })
            count += 1
            i = last + 1
            continue
        buf.append(line)
        i += 1
    flush()
    return {"blocks": blocks, "review": "\n".join(lines[end:])}


def set_answer(text, profile, item_id, task, old, new):
    """Return the text with one answer changed; everything else stays as is."""
    items = [b for b in parse(text, profile)["blocks"] if b["type"] == "item"]
    item = next((b for b in items if b["id"] == item_id), None)
    if item is None or item["task"] != task:
        raise Conflict
    new = " ".join(new.split())
    if item["answer"] == new:
        return text
    if item["answer"] != old:
        raise Conflict
    lines = text.splitlines(keepends=True)
    first, last = item["lines"]
    body = lines[last].rstrip("\r\n")
    ending = lines[last][len(body):]
    prefix = ARROW.match(lines[first].rstrip("\r\n")).group(1)
    lines[first:last + 1] = [prefix + (" " + new if new else "") + ending]
    return "".join(lines)


def title_of(path):
    for line in read(path).splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def due_topics(log, today):
    """Topics to revise from the progress log: the date has come or is not set."""
    result, inside = [], False
    for line in log.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower() == "to revise"
        item = re.match(r"^[-*]\s+(.+)", line)
        if not item or item.group(1).startswith("("):
            continue
        dated = re.match(r"(.+?) — (.*\bnext:? (\d{4}-\d\d-\d\d).*)", item.group(1))
        if dated:
            title, details, planned = dated.groups()
            if planned > today:
                continue
            checked = re.search(r"checked:? (\d{4}-\d\d-\d\d)", details)
            score = re.search(r"\d+/\d+", details)
            checked, score = checked.group(1) if checked else "", score.group() if score else ""
        elif inside:
            title, checked, score = re.split(r" — |:\*\*|: ", item.group(1))[0], "", ""
        else:
            continue
        title = re.sub(r"\*\*|`|\[([^\]]*)\]\([^)]*\)", r"\1", title).strip()
        result.append({"title": title, "checked": checked, "score": score})
    return result


def native_of(profile):
    """The native language and whether the learner wants more of it."""
    name, line = NATIVE.search(profile), EXPLAIN.search(profile)
    if not name or not line:
        return None
    return {"name": name.group(1).strip(), "more": bool(MORE.search(line.group(2)))}


def set_native(profile, more):
    """Return the profile with "more native language" added or removed."""
    def change(match):
        rest = MORE.sub("", match.group(2)).rstrip()
        if more:
            rest = rest.removesuffix(".") + ("; " if rest.strip() else " ") + "more native language."
        return match.group(1) + rest
    return EXPLAIN.sub(change, profile, count=1)


class Store:
    def __init__(self, users):
        self.users = users

    def learners(self):
        if not self.users.is_dir():
            return []
        return sorted(p.name for p in self.users.iterdir()
                      if p.is_dir() and not p.name.startswith("."))

    def files(self, learner, kind):
        folder = self.users / learner / kind
        return {p.name: p for p in folder.glob("*.md")} if folder.is_dir() else {}

    def find(self, learner, kind, name):
        """Only names that are really in the list: no paths from the request."""
        if learner not in self.learners():
            return None
        return self.files(learner, kind).get(name)

    def image(self, learner, name):
        folder = self.users / learner / "images"
        if learner not in self.learners() or not folder.is_dir():
            return None
        return next((p for p in folder.iterdir() if p.name == name and p.suffix in IMAGES), None)

    def profile(self, learner):
        path = self.users / learner / "profile.md"
        return read(path) if path.is_file() else ""

    def index(self):
        result = []
        for learner in self.learners():
            profile = self.profile(learner)
            lessons = self.files(learner, "lessons")
            exercises = self.files(learner, "exercises")
            rows = []
            for name in sorted(set(lessons) | set(exercises), reverse=True):
                row = {"name": name, "exercise": name in exercises,
                       "title": title_of(lessons.get(name) or exercises[name])}
                if name in exercises:
                    parsed = parse(read(exercises[name]), profile)
                    items = [b for b in parsed["blocks"] if b["type"] == "item"]
                    row["checked"] = "\n### " in parsed["review"]
                    row["total"] = len(items)
                    row["done"] = sum(bool(b["answer"]) for b in items)
                    row["next"] = next((i for i, b in enumerate(items) if not b["answer"]), 0)
                rows.append(row)
            log = self.users / learner / "english-progress.md"
            due = due_topics(read(log), date.today().isoformat()) if log.is_file() else []
            result.append({"learner": learner, "files": rows, "due": due,
                           "native": native_of(profile)})
        return result

    def page(self, learner, name):
        exercise = self.find(learner, "exercises", name)
        lesson = self.find(learner, "lessons", name)
        if not exercise and not lesson:
            return None
        return {
            "exercise": parse(read(exercise), self.profile(learner)) if exercise else None,
            "lesson": read(lesson) if lesson else None,
        }

    def save(self, learner, name, item_id, task, old, new):
        path = self.find(learner, "exercises", name)
        if not path:
            raise FileNotFoundError(name)
        with LOCK:
            before = read(path)
            after = set_answer(before, self.profile(learner), item_id, task, old, new)
            if after != before:
                write(path, after)

    def set_native(self, learner, more):
        if learner not in self.learners():
            raise FileNotFoundError(learner)
        with LOCK:
            before = self.profile(learner)
            if not native_of(before):
                raise FileNotFoundError("profile.md")
            after = set_native(before, more)
            if after != before:
                write(self.users / learner / "profile.md", after)


def make_handler(store, chat):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(
                body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind if kind.startswith(("font/", "image/")) else kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def allowed(self):
            """Keep other websites open in the browser away from the files."""
            port = self.server.server_address[1]
            hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
            origin = self.headers.get("Origin")
            return (self.headers.get("Host") in hosts
                    and (origin is None or origin in {"http://" + h for h in hosts}))

        def do_GET(self):
            if not self.allowed():
                return self.reply(403, {"error": "forbidden"})
            url = urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            if url.path == "/":
                return self.reply(200, (WEB / "index.html").read_bytes(), "text/html")
            if url.path.startswith("/fonts/"):
                font = FONTS.get(url.path[len("/fonts/"):])   # only names from the folder
                return self.reply(200, font.read_bytes(), "font/woff2") if font else \
                    self.reply(404, {"error": "not found"})
            if url.path == "/api/image":
                image = store.image(query.get("learner", ""), query.get("name", ""))
                return self.reply(200, image.read_bytes(), IMAGES[image.suffix]) if image else \
                    self.reply(404, {"error": "not found"})
            if url.path == "/api/index":
                return self.reply(200, store.index())
            if url.path == "/api/chat":
                return self.reply(200, chat.state())
            if url.path == "/api/page":
                page = store.page(query.get("learner", ""), query.get("name", ""))
                return self.reply(200 if page else 404, page or {"error": "not found"})
            self.reply(404, {"error": "not found"})

        def do_POST(self):
            if not self.allowed():
                return self.reply(403, {"error": "forbidden"})
            if self.path not in ("/api/answer", "/api/native", "/api/chat", "/api/chat/stop", "/api/chat/reset"):
                return self.reply(404, {"error": "not found"})
            try:
                size = int(self.headers.get("Content-Length", 0))
                if not 0 < size <= 100_000:
                    raise ValueError
                data = json.loads(self.rfile.read(size))
                if self.path.startswith("/api/chat"):
                    return self.chat(data)
                if self.path == "/api/native":
                    if not isinstance(data["learner"], str) or type(data["more"]) is not bool:
                        raise ValueError
                    store.set_native(data["learner"], data["more"])
                    return self.reply(200, {"ok": True})
                args = [data[k] for k in ("learner", "name", "id", "task", "old", "new")]
                if type(args[2]) is not int or not all(
                        isinstance(a, str) for a in args[:2] + args[3:]):
                    raise ValueError
            except (ValueError, KeyError, TypeError, AttributeError):
                return self.reply(400, {"error": "bad request"})
            except FileNotFoundError:
                return self.reply(404, {"error": "not found"})
            try:
                store.save(*args)
            except Conflict:
                return self.reply(409, {"error": "conflict"})
            except FileNotFoundError:
                return self.reply(404, {"error": "not found"})
            self.reply(200, {"ok": True})

        def chat(self, data):
            try:
                if self.path.endswith("/stop"):
                    chat.stop()
                elif self.path.endswith("/reset"):
                    chat.reset()
                else:
                    text, note, checking, agent = (
                        data.get(k, "") for k in ("text", "note", "checking", "agent"))
                    if not all(isinstance(v, str) for v in (text, note, checking, agent)) or not text.strip():
                        raise ValueError
                    chat.send(text.strip(), note, checking, agent)
            except Busy:
                return self.reply(409, {"error": "busy"})
            self.reply(200, chat.state())

        def log_message(self, *args):
            pass

    return Handler


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"   # on Windows it would let two programs share the port

    def server_bind(self):
        """Skip the host name lookup of HTTPServer: it can take a minute."""
        TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


def main():
    parser = argparse.ArgumentParser(description="Exercises in the browser")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--users", type=Path, default=WEB.parent / "users")
    parser.add_argument("--no-open", action="store_true", help="do not open the browser")
    args = parser.parse_args()
    chat = Chat(args.users.resolve().parent)
    try:
        server = Server(("127.0.0.1", args.port), make_handler(Store(args.users), chat))
    except OSError:   # already started: only open the page
        url = f"http://localhost:{args.port}/"
        with urlopen(url + "api/index", timeout=5):
            print(f"{url}\nAlready running", flush=True)
        if not args.no_open:
            webbrowser.open(url)
        return
    url = f"http://localhost:{server.server_address[1]}/"
    print(f"{url}\nCtrl+C to stop", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        chat.stop()


if __name__ == "__main__":
    main()
