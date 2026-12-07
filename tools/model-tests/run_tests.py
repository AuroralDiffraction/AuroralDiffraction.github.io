#!/usr/bin/env python3
"""Test local models on a set of prompts and publish the results in a blog post.

Interactive: run it with no arguments and it asks for everything.

    python tools/model-tests/run_tests.py

For each chosen setup in data/llama.yaml it starts that setup's `llama serve` command, waits for
the model to load, then sends each prompt through the pi coding agent (the "harness") in a fresh,
empty folder. While pi works, the llama.cpp server log is read for its timing lines, which give
the prefill (prompt processing) and decode (generation) speed of every request. Afterwards it
collects pi's final answer, its thinking, any SVG/HTML the model produced, and the settings, and
writes them into a blog post folder:

    content/blog/<post>/
    ├── index.md                         made from post-template.md (only if the post is new)
    └── model-tests/
        ├── results.json                 everything the page shows
        └── <run-id>/<prompt-id>/        output.txt, thinking.txt, the SVG/HTML file

The page shows them with the {{< model-tests >}} shortcode. See README.md next to this file.

Needs: Python 3.9+, PyYAML (pip install pyyaml), pi (npm install -g @earendil-works/pi-coding-agent)
and llama.cpp. Settings that differ per computer (where the model files are, which llama/pi to
run) are asked once and kept in config.local.json next to this script.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("This script needs PyYAML. Install it with:  python -m pip install pyyaml")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LLAMA_YAML = ROOT / "data" / "llama.yaml"
PROMPTS_YAML = HERE / "prompts.yaml"
TEMPLATE = HERE / "post-template.md"
CONFIG_FILE = HERE / "config.local.json"
WORK_DIR = HERE / "work"
BLOG_DIR = ROOT / "content" / "blog"
RESULTS_SUBDIR = "model-tests"
PI_PROVIDER = "local-test"
IS_WINDOWS = os.name == "nt"

DEFAULT_CONFIG = {
    "models_dir": {},            # setup or machine id -> folder the command is run in
    "executables": {},           # e.g. {"llama": "C:/llama.cpp/llama.exe"}
    "pi_command": None,          # e.g. ["node", "C:/.../dist/cli.js"]; found automatically if null
    "pi_extra_args": [],         # added to every pi call
    "pi_reasoning": True,        # tell pi the model thinks (it then reads reasoning_content)
    "pi_thinking": None,         # --thinking <level> for pi; null = the command's reasoning_effort, if any
    "max_tokens": None,          # max answer tokens pi asks for; null = the server's context size
    "tools": "files",            # none | files | all  (default choice in the menu)
    "server_start_timeout": 900, # seconds to wait for the model to load
    "prompt_timeout": 7200,      # seconds before a single prompt is stopped
    "publish_thinking": True,    # copy the model's thinking next to its answer
    "inline_limit": 40000,       # longer answers are linked instead of shown inline
}


# --------------------------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------------------------

def text(v, lang="en") -> str:
    """Plain text from a value that may be {en: ..., zh: ...}."""
    if isinstance(v, dict):
        return str(v.get(lang) or v.get("en") or next(iter(v.values()), ""))
    return "" if v is None else str(v)


def slugify(s: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return s or "item"


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def ask(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default not in (None, "") else ""
    try:
        ans = input(f"{prompt}{suffix}: ").strip()
    except EOFError:
        ans = ""
    return ans if ans else (default or "")


def ask_yes(prompt: str, default: bool = True) -> bool:
    ans = ask(prompt + (" (Y/n)" if default else " (y/N)"), "").lower()
    return default if not ans else ans.startswith("y")


def pick_many(title: str, items: list[str], default: str = "all") -> list[int]:
    """Numbered menu; accepts '1,3', '2-4' or 'all'. Returns 0-based indices."""
    print(f"\n{title}")
    for i, it in enumerate(items, 1):
        print(f"  {i:>2}. {it}")
    while True:
        ans = ask("Choose (e.g. 1,3 or 2-4 or all)", default).lower().replace(" ", "")
        if ans in ("all", "a", "*"):
            return list(range(len(items)))
        try:
            out: list[int] = []
            for part in ans.split(","):
                if "-" in part:
                    a, b = part.split("-")
                    out += list(range(int(a) - 1, int(b)))
                elif part:
                    out.append(int(part) - 1)
            if out and all(0 <= i < len(items) for i in out):
                return sorted(set(out), key=out.index)
        except ValueError:
            pass
        print("  Not understood, try again.")


def pick_one(title: str, items: list[str], default: int = 1) -> int:
    print(f"\n{title}")
    for i, it in enumerate(items, 1):
        print(f"  {i:>2}. {it}")
    while True:
        ans = ask("Choose", str(default))
        if ans.isdigit() and 1 <= int(ans) <= len(items):
            return int(ans) - 1
        print("  Not understood, try again.")


def fmt_secs(s: float | None) -> str:
    if s is None:
        return "-"
    s = int(round(s))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}h {m:02d}m" if h else (f"{m}m {sec:02d}s" if m else f"{sec}s")


def load_yaml(p: Path):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_config() -> dict:
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_FILE.exists():
        try:
            cfg.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            sys.exit(f"{CONFIG_FILE} is not valid JSON: {e}")
    return cfg


def save_config(cfg: dict) -> None:
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def http_json(url: str, timeout: float = 5.0):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def http_text(url: str, timeout: float = 5.0) -> str:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


# --------------------------------------------------------------------------------------------
# the llama command
# --------------------------------------------------------------------------------------------

def _split_powershell(s: str) -> list[str]:
    """Split a PowerShell command line the way it reaches a native program."""
    out, cur, i, have = [], [], 0, False
    while i < len(s):
        c = s[i]
        if c.isspace():
            if have:
                out.append("".join(cur)); cur, have = [], False
            i += 1
        elif c == "'":
            have = True
            i += 1
            while i < len(s):
                if s[i] == "'" and i + 1 < len(s) and s[i + 1] == "'":
                    cur.append("'"); i += 2
                elif s[i] == "'":
                    i += 1; break
                else:
                    cur.append(s[i]); i += 1
        elif c == '"':
            have = True
            i += 1
            while i < len(s):
                if s[i] == "`" and i + 1 < len(s):
                    cur.append(s[i + 1]); i += 2
                elif s[i] == '"':
                    i += 1; break
                else:
                    cur.append(s[i]); i += 1
        elif c == "`" and i + 1 < len(s):
            have = True; cur.append(s[i + 1]); i += 2
        else:
            have = True; cur.append(c); i += 1
    if have:
        out.append("".join(cur))
    # Windows PowerShell needs \" to keep quotes inside an argument; the program sees a plain ".
    return [t.replace('\\"', '"') for t in out]


def split_command(cmd: str, shell: str | None) -> list[str]:
    shell = (shell or "bash").lower()
    cont = {"powershell": "`", "pwsh": "`", "cmd": "^"}.get(shell, "\\")
    lines = []
    for line in cmd.strip().splitlines():
        line = line.rstrip()
        bare = line.strip()
        if not bare or bare.startswith("#") or (shell == "cmd" and (bare.lower().startswith("rem ") or bare.startswith("::") or bare.lower() == "@echo off")):
            continue  # comments, shebangs and blank lines in a command file
        if line.endswith(cont):
            line = line[: -len(cont)]
        lines.append(line.strip())
    joined = " ".join(l for l in lines if l)
    if shell in ("powershell", "pwsh"):
        return _split_powershell(joined)
    if shell == "cmd":
        return [t.replace('\\"', '"') for t in shlex.split(joined, posix=False)]
    return shlex.split(joined, posix=True)


SHELL_BY_EXT = {".ps1": "powershell", ".sh": "bash", ".bash": "bash", ".cmd": "cmd", ".bat": "cmd", ".txt": None}


def load_command(setup: dict) -> dict:
    """Fill in `command` from `commandFile` (a path relative to the repo folder, or absolute).

    The shell for parsing comes from `shell:`, else from the file's extension (.ps1, .sh, .cmd/.bat).
    """
    f = setup.get("commandFile")
    if not f:
        return setup
    path = Path(f).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    if not path.is_file():
        print(f"  Warning: commandFile {f!r} of {text(setup.get('name'))!r} not found ({path}); skipping it.")
        setup["command"] = None
        return setup
    setup["command"] = path.read_text(encoding="utf-8-sig")
    setup["shell"] = setup.get("shell") or SHELL_BY_EXT.get(path.suffix.lower()) or "bash"
    setup["_command_file"] = str(path)
    return setup


def flag_value(argv: list[str], *names: str) -> str | None:
    for i, a in enumerate(argv):
        for n in names:
            if a == n and i + 1 < len(argv):
                return argv[i + 1]
            if a.startswith(n + "="):
                return a.split("=", 1)[1]
    return None


# Command-line options worth showing as "settings" on the page, by the name shown.
SETTING_FLAGS = {
    "context": ("-c", "--ctx-size"), "gpu_layers": ("-ngl", "--gpu-layers", "--n-gpu-layers"),
    "cpu_moe_layers": ("--n-cpu-moe",), "flash_attention": ("-fa", "--flash-attn"),
    "kv_cache_k": ("-ctk", "--cache-type-k"), "kv_cache_v": ("-ctv", "--cache-type-v"),
    "batch": ("-b", "--batch-size"), "ubatch": ("-ub", "--ubatch-size"),
    "threads": ("-t", "--threads"), "threads_batch": ("-tb", "--threads-batch"),
    "speculative": ("--spec-type",), "draft_max": ("--spec-draft-n-max", "--draft-max"),
    "chat_template_kwargs": ("--chat-template-kwargs",), "parallel": ("-np", "--parallel"),
}
# Sampling values come from the server itself (/props), so they are not repeated from the command.


# --------------------------------------------------------------------------------------------
# the llama.cpp server
# --------------------------------------------------------------------------------------------

class Server:
    """A llama serve process whose output is collected line by line."""

    def __init__(self, argv: list[str], cwd: Path, log_path: Path, verbose: bool = False):
        self.argv, self.cwd, self.log_path, self.verbose = argv, cwd, log_path, verbose
        self.lines: list[str] = []
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None

    def start(self) -> None:
        flags = subprocess.CREATE_NEW_PROCESS_GROUP if IS_WINDOWS else 0
        self.proc = subprocess.Popen(
            self.argv, cwd=str(self.cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", bufsize=1,
            creationflags=flags, start_new_session=not IS_WINDOWS,
        )
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        assert self.proc and self.proc.stdout
        with open(self.log_path, "a", encoding="utf-8") as log:
            for line in self.proc.stdout:
                line = line.rstrip("\n")
                with self.lock:
                    self.lines.append(line)
                log.write(line + "\n"); log.flush()
                if self.verbose:
                    print(f"    [server] {line}")

    def mark(self) -> int:
        with self.lock:
            return len(self.lines)

    def since(self, mark: int) -> list[str]:
        with self.lock:
            return self.lines[mark:]

    def alive(self) -> bool:
        return bool(self.proc) and self.proc.poll() is None

    def stop(self) -> None:
        if not self.proc or self.proc.poll() is not None:
            return
        try:
            if IS_WINDOWS:
                self.proc.send_signal(signal.CTRL_BREAK_EVENT)
            else:
                os.killpg(self.proc.pid, signal.SIGINT)
            self.proc.wait(timeout=20)
        except Exception:
            self.proc.kill()
            self.proc.wait(timeout=10)


def wait_healthy(base: str, server: Server | None, timeout: float) -> None:
    t0, last = time.time(), ""
    while time.time() - t0 < timeout:
        if server and not server.alive():
            tail = "\n".join(server.lines[-25:])
            raise RuntimeError(f"llama serve stopped while loading. Last lines of its output:\n{tail}")
        try:
            h = http_json(base + "/health", timeout=3)
            if str(h.get("status", "ok")).lower() == "ok":
                print(f"\r  Model loaded after {fmt_secs(time.time() - t0)}.{' ' * 20}")
                return
            last = str(h.get("status"))
        except urllib.error.HTTPError as e:  # 503 while loading
            last = f"HTTP {e.code}"
        except Exception:
            last = "not answering yet"
        print(f"\r  Waiting for the server ({fmt_secs(time.time() - t0)}, {last})...   ", end="", flush=True)
        time.sleep(2)
    raise RuntimeError(f"The server didn't become ready within {fmt_secs(timeout)}.")


RE_PROMPT = re.compile(r"prompt eval time\s*=\s*([\d.]+)\s*ms\s*/\s*(\d+)\s*tokens", re.I)
RE_EVAL = re.compile(r"(?<!prompt )\beval time\s*=\s*([\d.]+)\s*ms\s*/\s*(\d+)\s*(?:tokens|runs)", re.I)
RE_DRAFT = re.compile(r"draft acceptance rate\s*=\s*([\d.]+)(?:\s*\(\s*(\d+)\s*accepted\s*/\s*(\d+)\s*generated)?", re.I)


def parse_timings(lines: list[str]) -> dict:
    """Per-request timings from llama.cpp's log lines ("prompt eval time = ...", "eval time = ...")."""
    reqs: list[dict] = []
    drafts = [0, 0]
    rates = []
    for line in lines:
        m = RE_PROMPT.search(line)
        if m:
            reqs.append({"prompt_ms": float(m.group(1)), "prompt_tokens": int(m.group(2))})
            continue
        m = RE_EVAL.search(line)
        if m:
            if not reqs or "gen_ms" in reqs[-1]:
                reqs.append({})
            reqs[-1].update({"gen_ms": float(m.group(1)), "gen_tokens": int(m.group(2))})
            continue
        m = RE_DRAFT.search(line)
        if m:
            rates.append(float(m.group(1)))
            if m.group(2):
                drafts[0] += int(m.group(2)); drafts[1] += int(m.group(3))
    return summarise(reqs, drafts, rates, source="log")


def summarise(reqs: list[dict], drafts=(0, 0), rates=(), source="log") -> dict:
    pt = sum(r.get("prompt_tokens", 0) for r in reqs)
    pms = sum(r.get("prompt_ms", 0.0) for r in reqs)
    gt = sum(r.get("gen_tokens", 0) for r in reqs)
    gms = sum(r.get("gen_ms", 0.0) for r in reqs)
    acc = None
    if drafts[1]:
        acc = drafts[0] / drafts[1]
    elif rates:
        acc = sum(rates) / len(rates)
    return {
        "source": source if reqs else None,
        "requests": len(reqs),
        "prefill": {"tokens": pt, "seconds": round(pms / 1000, 3), "tps": round(pt / (pms / 1000), 1) if pms else None},
        "decode": {"tokens": gt, "seconds": round(gms / 1000, 3), "tps": round(gt / (gms / 1000), 1) if gms else None},
        "draft_acceptance": round(acc, 3) if acc is not None else None,
        "per_request": reqs,
    }


METRIC_NAMES = {
    "pt": "llamacpp:prompt_tokens_total", "ps": "llamacpp:prompt_seconds_total",
    "gt": "llamacpp:tokens_predicted_total", "gs": "llamacpp:tokens_predicted_seconds_total",
}


def read_metrics(base: str) -> dict | None:
    """Counters from /metrics (only when the server was started with --metrics)."""
    try:
        body = http_text(base + "/metrics", timeout=3)
    except Exception:
        return None
    out = {}
    for key, name in METRIC_NAMES.items():
        m = re.search(rf"^{re.escape(name)}(?:{{[^}}]*}})?\s+([\d.eE+-]+)", body, re.M)
        if m:
            out[key] = float(m.group(1))
    return out if len(out) == 4 else None


def timings_from_metrics(before: dict, after: dict) -> dict:
    d = {k: after[k] - before[k] for k in METRIC_NAMES}
    req = {"prompt_tokens": int(d["pt"]), "prompt_ms": d["ps"] * 1000, "gen_tokens": int(d["gt"]), "gen_ms": d["gs"] * 1000}
    s = summarise([req], source="metrics")
    s["requests"] = None  # counters can't tell how many requests there were
    s["per_request"] = []
    return s


# --------------------------------------------------------------------------------------------
# the pi harness
# --------------------------------------------------------------------------------------------

def find_pi(cfg: dict) -> list[str]:
    if cfg.get("pi_command"):
        return list(cfg["pi_command"])
    exe = shutil.which("pi")
    if not exe:
        sys.exit("pi wasn't found. Install it with  npm install -g @earendil-works/pi-coding-agent  "
                 "or set \"pi_command\" in config.local.json.")
    if IS_WINDOWS and exe.lower().endswith((".cmd", ".bat", ".ps1")):
        # npm's .cmd wrappers go through cmd.exe, which mangles prompts with quotes and newlines.
        # Run pi's JavaScript entry point with node instead.
        base = Path(exe).parent / "node_modules"
        for pkg in ("@earendil-works/pi-coding-agent", "@mariozechner/pi-coding-agent"):
            pj = base / pkg / "package.json"
            if pj.exists():
                meta = json.loads(pj.read_text(encoding="utf-8"))
                b = meta.get("bin")
                rel = b if isinstance(b, str) else (b.get("pi") if isinstance(b, dict) else None)
                node = shutil.which("node")
                if rel and node:
                    return [node, str((pj.parent / rel).resolve())]
        print("  Note: running pi through its .cmd wrapper; if prompts arrive garbled, set pi_command in config.local.json.")
    return [exe]


def pi_version(pi_cmd: list[str]) -> str | None:
    try:
        r = subprocess.run(pi_cmd + ["--version"], capture_output=True, text=True, timeout=30)
        return (r.stdout or r.stderr).strip().splitlines()[-1] if (r.stdout or r.stderr) else None
    except Exception:
        return None


def write_pi_agent_dir(agent_dir: Path, base: str, model_id: str, name: str, n_ctx: int | None, cfg: dict) -> None:
    model = {"id": model_id, "name": name, "reasoning": bool(cfg.get("pi_reasoning", True))}
    if n_ctx:
        model["contextWindow"] = int(n_ctx)
    mt = cfg.get("max_tokens") or n_ctx
    if mt:
        model["maxTokens"] = int(mt)
    models = {"providers": {PI_PROVIDER: {
        "baseUrl": base + "/v1", "api": "openai-completions", "apiKey": "local", "models": [model]}}}
    agent_dir.mkdir(parents=True, exist_ok=True)
    (agent_dir / "models.json").write_text(json.dumps(models, indent=2), encoding="utf-8")


TOOL_ARGS = {"none": ["--no-tools"], "files": ["--tools", "read,write,edit"], "all": []}


def pi_args(model_id: str, agent_dir: Path, tools: str, cfg: dict, thinking: str | None = None) -> list[str]:
    args = ["--agent-dir", str(agent_dir), "--no-session", "--mode", "json",
            "--provider", PI_PROVIDER, "--model", model_id, "--offline",
            "--no-context-files", "--no-skills", "--no-extensions", "--no-prompt-templates"]
    if thinking:
        args += ["--thinking", str(thinking)]
    return args + TOOL_ARGS[tools] + list(cfg.get("pi_extra_args") or [])


# Options that take a value, and options the tests can't do without.
VALUE_FLAGS = {"--agent-dir", "--mode", "--provider", "--model", "--thinking", "--tools", "-t",
               "--session-dir", "--exclude-tools", "-xt"}
REQUIRED_FLAGS = {"--mode", "--provider", "--model"}
RE_UNKNOWN = re.compile(r"unknown (?:option|argument|flag)s?:?\s*['\"`]?(-{1,2}[\w-]*)", re.I)
UPDATE_PI = "npm install -g @earendil-works/pi-coding-agent"
PI_STATE = {"separator": True}  # whether this pi takes `--` before the prompt


def drop_flag(args: list[str], flag: str) -> bool:
    """Remove an option (and its value) from pi's arguments. Returns False if it wasn't there."""
    if flag not in args:
        return False
    i = args.index(flag)
    del args[i: i + (2 if flag in VALUE_FLAGS and i + 1 < len(args) else 1)]
    return True


RE_EFFORT = re.compile(r"reasoning_effort\W+(\w+)\W+is not supported.*?supported levels:\s*([\w ,]+)", re.I | re.S)
EFFORT_ORDER = ["off", "minimal", "low", "medium", "high", "xhigh", "max"]


def set_flag(args: list[str], flag: str, value: str) -> None:
    if flag in args:
        args[args.index(flag) + 1] = value
    else:
        args += [flag, value]


def run_pi_adapting(pi_cmd: list[str], args: list[str], prompt: str, cwd: Path, env: dict,
                    timeout: float, events_path: Path, wanted_effort: str | None = None,
                    no_reasoning=None) -> dict:
    """Run pi; if this version rejects an optional option, drop it (for this and later prompts) and retry.

    `args` is changed in place, so the options that worked are the ones recorded in results.json.
    The agent folder is also passed as PI_CODING_AGENT_DIR, so --agent-dir can go.
    """
    for _ in range(12):
        call = pi_cmd + args + (["--"] if PI_STATE["separator"] else []) + [prompt]
        res = run_pi(call, cwd, env, timeout, events_path)
        err = res.get("error") or ""
        # The chat template refuses pi's thinking level: pick one it supports and ask again.
        e = RE_EFFORT.search(err)
        if e and not res["answer"]:
            sent = e.group(1).lower()
            levels = [l.strip().lower() for l in e.group(2).split(",") if l.strip()]
            pick = wanted_effort if wanted_effort in levels else None
            if not pick:
                ranked = [l for l in EFFORT_ORDER if l in levels]
                pick = ranked[-1] if ranked else (levels[-1] if levels else None)
            already = "--thinking" in args and args[args.index("--thinking") + 1].lower() == pick
            if pick and not already and not PI_STATE.get("no_thinking_flag"):
                print(f"    The chat template doesn't accept thinking level {sent!r} (it takes {', '.join(levels)}); "
                      f"retrying with {pick!r}.")
                set_flag(args, "--thinking", pick)
                continue
            if no_reasoning and not PI_STATE.get("no_reasoning"):
                PI_STATE["no_reasoning"] = True
                no_reasoning()
                print("    pi keeps sending a thinking level the template refuses; telling pi the model doesn't "
                      "think, so the server's own setting applies.")
                continue
            return res
        m = RE_UNKNOWN.search(err)
        if not m or res["turns"]:
            return res
        flag = m.group(1)
        if flag == "--":
            PI_STATE["separator"] = False
            print("    This pi doesn't take `--` before the prompt; retrying without it.")
            continue
        if flag == "--thinking":
            PI_STATE["no_thinking_flag"] = True  # this pi can't be told a thinking level
        if flag in REQUIRED_FLAGS or not drop_flag(args, flag):
            res["error"] += f"  (this pi is too old for the test script; update it with:  {UPDATE_PI})"
            return res
        note = "  The model may now use pi's default tools." if flag in ("--no-tools", "--tools", "-t") else ""
        print(f"    This pi doesn't know {flag}; retrying without it.{note}")
    return res


def _content_parts(message: dict):
    c = message.get("content")
    if isinstance(c, str):
        yield "text", c
        return
    for part in c or []:
        if not isinstance(part, dict):
            continue
        t = part.get("type", "")
        if t == "text":
            yield "text", part.get("text", "")
        elif t in ("thinking", "reasoning"):
            yield "thinking", part.get("thinking") or part.get("text") or ""
        elif t in ("toolCall", "tool_call", "tool_use"):
            yield "tool", part.get("name") or part.get("toolName") or "?"


def run_pi(cmd: list[str], cwd: Path, env: dict, timeout: float, events_path: Path) -> dict:
    """Run pi in JSON mode, show progress, and collect the answer, thinking and tool calls."""
    t0 = time.time()
    proc = subprocess.Popen(cmd, cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", bufsize=1)
    stderr: list[str] = []
    threading.Thread(target=lambda: stderr.extend(proc.stderr), daemon=True).start()  # type: ignore[arg-type]
    hit_limit = threading.Event()

    def _stop():
        hit_limit.set()
        proc.kill()

    timer = threading.Timer(timeout, _stop)
    timer.start()

    assistant_msgs: list[dict] = []
    tools: list[str] = []
    usage = {"input": 0, "output": 0}
    chars = {"text": 0, "thinking": 0}
    phase = "waiting for the first token"
    last_print = 0.0
    error = None
    with open(events_path, "w", encoding="utf-8") as ev:
        for line in proc.stdout:  # type: ignore[union-attr]
            ev.write(line)
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            typ = e.get("type")
            if typ == "message_update":
                a = e.get("assistantMessageEvent") or {}
                at = a.get("type", "")
                if at == "text_delta":
                    chars["text"] += len(a.get("delta", "")); phase = "writing"
                elif at == "thinking_delta":
                    chars["thinking"] += len(a.get("delta", "")); phase = "thinking"
                elif at.startswith("toolcall"):
                    phase = "calling a tool"
            elif typ == "tool_execution_start":
                name = e.get("toolName", "?")
                tools.append(name)
                arg = e.get("args") or {}
                what = arg.get("path") or arg.get("file_path") or arg.get("command") or ""
                print(f"\r    tool: {name} {str(what)[:60]}{' ' * 30}")
            elif typ == "message_end":
                m = e.get("message") or {}
                if m.get("role") == "assistant":
                    assistant_msgs.append(m)
                    u = m.get("usage") or {}
                    usage["input"] += int(u.get("input") or 0)
                    usage["output"] += int(u.get("output") or 0)
                    if m.get("errorMessage") or m.get("stopReason") == "error":
                        error = m.get("errorMessage") or "the model returned an error"
            now = time.time()
            if now - last_print > 0.5:
                last_print = now
                print(f"\r    {fmt_secs(now - t0):>8}  {phase:<26} thinking {chars['thinking']:>7,} chars  "
                      f"answer {chars['text']:>7,} chars", end="", flush=True)
    proc.wait()
    timer.cancel()
    print()
    timed_out = hit_limit.is_set()

    answer, thinking = "", []
    for m in assistant_msgs:
        for kind, val in _content_parts(m):
            if kind == "thinking" and val:
                thinking.append(val)
    # The answer is the text of the last assistant message that has any.
    for m in reversed(assistant_msgs):
        parts = [v for k, v in _content_parts(m) if k == "text" and v.strip()]
        if parts:
            answer = "\n\n".join(parts)
            break
    if proc.returncode not in (0, None) and not error:
        error = f"pi exited with code {proc.returncode}: " + "".join(stderr)[-800:].strip()
    return {
        "answer": answer, "thinking": "\n\n---\n\n".join(thinking), "tools": tools, "usage": usage,
        "turns": len(assistant_msgs), "wall_s": round(time.time() - t0, 2),
        "error": "stopped after the time limit" if timed_out else error,
    }


# --------------------------------------------------------------------------------------------
# finding the produced SVG / HTML
# --------------------------------------------------------------------------------------------

KIND_EXT = {"svg": [".svg"], "html": [".html", ".htm"]}
KIND_FENCE = {"svg": ("svg", "xml", "html"), "html": ("html", "htm")}


def find_artifact(kind: str | None, workdir: Path, answer: str, started: float) -> tuple[str, str] | None:
    """Return (content, source) for the prompt's expected output, or None."""
    if kind not in KIND_EXT:
        return None
    files = [p for p in workdir.rglob("*") if p.is_file() and p.suffix.lower() in KIND_EXT[kind]
             and p.stat().st_mtime >= started - 1]
    if files:
        best = max(files, key=lambda p: (p.stat().st_mtime, p.stat().st_size))
        return best.read_text(encoding="utf-8", errors="replace"), f"file {best.name}"
    blocks = re.findall(r"```([\w+-]*)[^\n]*\n(.*?)```", answer, re.S)
    marker = "<svg" if kind == "svg" else "<html"
    for lang, body in blocks:
        if lang.lower() in KIND_FENCE[kind] and marker in body.lower():
            return body.strip() + "\n", "code block"
    for lang, body in blocks:
        if marker in body.lower():
            return body.strip() + "\n", "code block"
    if kind == "svg":
        m = re.search(r"<svg\b.*?</svg>", answer, re.S | re.I)
        if m:
            return m.group(0) + "\n", "answer text"
    else:
        m = re.search(r"(<!doctype html.*?</html>|<html\b.*?</html>)", answer, re.S | re.I)
        if m:
            return m.group(0) + "\n", "answer text"
    return None


# --------------------------------------------------------------------------------------------
# the blog post
# --------------------------------------------------------------------------------------------

def list_test_posts() -> list[Path]:
    return sorted((p.parent for p in BLOG_DIR.glob(f"*/{RESULTS_SUBDIR}/results.json")), key=lambda p: p.name)


def section_for(prompt: dict) -> str:
    return f"## {text(prompt.get('title')) or prompt['id']}\n\n{{{{< model-tests prompt=\"{prompt['id']}\" >}}}}\n"


def create_post(slug: str, title: str, prompts: list[dict]) -> Path:
    post = BLOG_DIR / slug
    if (post / "index.md").exists():
        return post
    post.mkdir(parents=True, exist_ok=True)
    tpl = TEMPLATE.read_text(encoding="utf-8")
    body = (tpl.replace("{{TITLE}}", title.replace('"', '\\"'))
               .replace("{{DATE}}", dt.date.today().isoformat())
               .replace("{{SECTIONS}}", "\n".join(section_for(p) for p in prompts).rstrip() + "\n"))
    (post / "index.md").write_text(body, encoding="utf-8")
    print(f"  Created {post.relative_to(ROOT)}/index.md (a draft; edit the text around the results).")
    return post


def add_missing_sections(post: Path, prompts: list[dict]) -> None:
    idx = post / "index.md"
    if not idx.exists():
        return
    s = idx.read_text(encoding="utf-8")
    missing = [p for p in prompts if f'prompt="{p["id"]}"' not in s]
    if not missing:
        return
    add = "\n" + "\n".join(section_for(p) for p in missing)
    at = s.find("<!-- model-tests:end")
    s = (s[:at] + add.lstrip("\n") + "\n" + s[at:]) if at >= 0 else s.rstrip() + "\n" + add
    idx.write_text(s, encoding="utf-8")
    print(f"  Added {len(missing)} section(s) to {idx.relative_to(ROOT)}.")


def load_results(post: Path) -> dict:
    f = post / RESULTS_SUBDIR / "results.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return {"version": 1, "prompts": [], "runs": []}


def save_results(post: Path, data: dict) -> None:
    d = post / RESULTS_SUBDIR
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / "results.json.tmp"
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(d / "results.json")


def merge_prompts(data: dict, prompts: list[dict]) -> None:
    by_id = {p["id"]: p for p in data["prompts"]}
    for p in prompts:
        by_id[p["id"]] = {"id": p["id"], "title": p.get("title"), "kind": p.get("kind"), "prompt": p["prompt"]}
    order = [p["id"] for p in data["prompts"]] + [p["id"] for p in prompts if p["id"] not in {q["id"] for q in data["prompts"]}]
    data["prompts"] = [by_id[i] for i in order]


# --------------------------------------------------------------------------------------------
# main flow
# --------------------------------------------------------------------------------------------

def choose_setups(llama: dict, args) -> list[dict]:
    machines = {m.get("id"): m for m in llama.get("machines") or []}
    setups = [load_command(dict(s)) for s in llama.get("setups") or []]
    setups = [s for s in setups if s.get("command")]
    if not setups:
        sys.exit(f"No setups with a command in {LLAMA_YAML.relative_to(ROOT)}.")
    labels = []
    for s in setups:
        m = machines.get(s.get("machine"))
        labels.append(f"{text(s.get('name'))}  ({text(m.get('name')) if m else 'no machine'})")
    if args.setup:
        want = [w.strip().lower() for w in args.setup.split(",")]
        idx = [i for i, s in enumerate(setups) if text(s.get("name")).lower() in want or slugify(text(s.get("name"))) in want]
        if not idx:
            sys.exit(f"No setup named {args.setup!r}. Available: " + ", ".join(text(s.get('name')) for s in setups))
    else:
        idx = pick_many("Which model setups should be tested? (from data/llama.yaml)", labels, "1")
    out = []
    for i in idx:
        s = dict(setups[i])
        s["_machine"] = machines.get(s.get("machine")) or {}
        out.append(s)
    return out


def choose_prompts(all_prompts: list[dict], args) -> list[dict]:
    if args.prompts:
        want = {w.strip() for w in args.prompts.split(",")}
        chosen = [p for p in all_prompts if p["id"] in want]
        if not chosen:
            sys.exit(f"No prompts with id {args.prompts!r}. Available: " + ", ".join(p['id'] for p in all_prompts))
        return chosen
    labels = [f"{p['id']}: {text(p.get('title'))}" for p in all_prompts]
    return [all_prompts[i] for i in pick_many("Which prompts? (from prompts.yaml)", labels, "all")]


def choose_post(prompts: list[dict], args) -> Path:
    if args.post:
        post = BLOG_DIR / args.post
        if not (post / "index.md").exists():
            title = args.title or ask("Title of the new post", "Local model tests")
            create_post(args.post, title, prompts)
        return post
    existing = list_test_posts()
    labels = ["A new blog post"] + [f"content/blog/{p.name}/" for p in existing]
    i = pick_one("Where should the results go?", labels, 2 if existing else 1)
    if i > 0:
        return existing[i - 1]
    title = ask("Title of the new post", f"Local model tests, {dt.date.today():%B %Y}")
    slug = ask("Folder name (becomes the address)", slugify(title))
    return create_post(slugify(slug), title, prompts)


def resolve_cwd(setup: dict, cfg: dict, args) -> Path:
    key_s = slugify(text(setup.get("name")))
    key_m = setup.get("machine") or ""
    md = cfg.setdefault("models_dir", {})
    current = args.models_dir or setup.get("cwd") or md.get(key_s) or md.get(key_m) or os.getcwd()
    if args.models_dir or args.yes:
        path = Path(current).expanduser()
    else:
        path = Path(ask(f"  Folder to run the command in (where its model files are)", str(current))).expanduser()
    if not path.is_dir():
        sys.exit(f"  {path} is not a folder.")
    md[key_s] = str(path)
    if key_m and key_m not in md:
        md[key_m] = str(path)
    return path


def build_argv(setup: dict, cfg: dict) -> list[str]:
    argv = split_command(setup["command"], setup.get("shell"))
    exe_map = cfg.get("executables") or {}
    if argv and argv[0] in exe_map:
        argv[0] = exe_map[argv[0]]
    if argv:
        found = shutil.which(argv[0])
        if found:
            argv[0] = found
    return argv


def run_setup(setup: dict, prompts: list[dict], post: Path, cfg: dict, args, pi_cmd: list[str], pi_ver: str | None) -> None:
    name = text(setup.get("name"))
    print(f"\n=== {name} ===")
    argv = build_argv(setup, cfg)
    host = flag_value(argv, "--host") or "127.0.0.1"
    port = flag_value(argv, "--port") or "8080"
    client_host = "127.0.0.1" if host in ("0.0.0.0", "::", "") else host
    base = f"http://{client_host}:{port}"
    run_id = f"{slugify(name)}-{dt.datetime.now():%Y%m%d-%H%M}"
    work = WORK_DIR / run_id
    work.mkdir(parents=True, exist_ok=True)

    server = None
    attached = False
    try:
        http_json(base + "/health", timeout=2)
        attached = True
    except urllib.error.HTTPError:
        attached = True
    except Exception:
        pass
    if attached:
        print(f"  Something is already answering at {base}.")
        if args.yes or ask_yes("  Use that server as it is? (No: stop here so you can close it)", True):
            print("  Using it. Prefill/decode come from /metrics if it was started with --metrics; "
                  "its own log can't be read.")
        else:
            return
    else:
        cwd = resolve_cwd(setup, cfg, args)
        save_config(cfg)
        print("  Command:", " ".join(shlex.quote(a) for a in argv))
        print(f"  In: {cwd}")
        server = Server(argv, cwd, work / "server.log", verbose=args.verbose)
        try:
            server.start()
        except FileNotFoundError:
            sys.exit(f"  Couldn't start {argv[0]!r}. Put it on PATH, or map it in config.local.json under "
                     f"\"executables\", e.g. {{\"{Path(argv[0]).name}\": \"C:/llama.cpp/{Path(argv[0]).name}.exe\"}}.")
    try:
        wait_healthy(base, server, float(cfg["server_start_timeout"]))
        props = {}
        try:
            props = http_json(base + "/props", timeout=10)
        except Exception:
            pass
        model_id = flag_value(argv, "--alias", "-a") or "local"
        try:
            ms = http_json(base + "/v1/models", timeout=10).get("data") or []
            if ms:
                model_id = ms[0].get("id") or model_id
        except Exception:
            pass
        gen = props.get("default_generation_settings") or {}
        n_ctx = gen.get("n_ctx") or props.get("n_ctx") or (int(flag_value(argv, "-c", "--ctx-size") or 0) or None)
        agent_dir = work / "pi-agent"
        write_pi_agent_dir(agent_dir, base, model_id, name, n_ctx, cfg)
        params = gen.get("params") or gen
        sampling = {k: params.get(k) for k in ("temperature", "top_k", "top_p", "min_p", "repeat_penalty",
                                                "presence_penalty", "frequency_penalty", "n_predict", "seed")
                    if params.get(k) is not None}
        if sampling.get("seed") in (-1, 4294967295, 0xFFFFFFFF):
            sampling.pop("seed")  # "random seed", nothing to show
        flags = {k: flag_value(argv, *names) for k, names in SETTING_FLAGS.items()}
        flags = {k: v for k, v in flags.items() if v is not None}
        tools = args.tools or cfg.get("tools") or "files"
        # Thinking level for pi: config.local.json's pi_thinking, else the reasoning_effort in the
        # server command's --chat-template-kwargs, so pi asks for what the server is set up for.
        wanted_effort = None
        try:
            kw = json.loads(flag_value(argv, "--chat-template-kwargs") or "{}")
            wanted_effort = str(kw.get("reasoning_effort") or "").lower() or None
        except (json.JSONDecodeError, AttributeError):
            pass
        thinking = cfg.get("pi_thinking") or wanted_effort
        harness_args = pi_args(model_id, agent_dir, tools, cfg, thinking)

        def no_reasoning():
            cfg_copy = dict(cfg, pi_reasoning=False)
            write_pi_agent_dir(agent_dir, base, model_id, name, n_ctx, cfg_copy)
            drop_flag(harness_args, "--thinking")

        data = load_results(post)
        merge_prompts(data, prompts)
        old = [r for r in data["runs"] if r.get("setup") == name]
        if old:
            keep = (not args.yes) and not ask_yes(f"  This post already has {len(old)} run(s) of {name}. Replace them?", True)
            if not keep:
                for r in old:
                    shutil.rmtree(post / RESULTS_SUBDIR / r["id"], ignore_errors=True)
                data["runs"] = [r for r in data["runs"] if r.get("setup") != name]
        m = setup.get("_machine") or {}
        run = {
            "id": run_id, "setup": name, "date": now_iso(),
            "machine": {"id": m.get("id"), "name": text(m.get("name")), "specs": [text(x) for x in m.get("specs") or []]},
            "model": {"id": model_id, "path": props.get("model_path"), "quant": text(setup.get("quant")) or None,
                      "repo": setup.get("model"), "n_ctx": n_ctx},
            "command": setup["command"].strip(), "shell": setup.get("shell") or "bash",
            "command_file": os.path.relpath(setup["_command_file"], ROOT).replace("\\", "/") if setup.get("_command_file") else None,
            "settings": {"server_flags": flags, "sampling": sampling},
            "server": {"build": props.get("build_info"), "attached": attached},
            "harness": {"name": "pi", "version": pi_ver, "tools": tools,
                        "args": [a if a != str(agent_dir) else "<agent-dir>" for a in harness_args]},
            "results": [],
        }
        data["runs"].append(run)
        save_results(post, data)

        env = dict(os.environ, PI_OFFLINE="1", PI_CODING_AGENT_DIR=str(agent_dir))
        for n, p in enumerate(prompts, 1):
            print(f"\n  [{n}/{len(prompts)}] {p['id']}: {text(p.get('title'))}")
            pdir = work / p["id"]
            if pdir.exists():
                shutil.rmtree(pdir)
            pdir.mkdir(parents=True)
            started = time.time()
            mark = server.mark() if server else 0
            m_before = read_metrics(base)
            res = run_pi_adapting(pi_cmd, harness_args, p["prompt"], pdir, env, float(cfg["prompt_timeout"]),
                                  work / f"{p['id']}.events.jsonl", wanted_effort or cfg.get("pi_thinking"), no_reasoning)
            run["harness"]["args"] = [a if a != str(agent_dir) else "<agent-dir>" for a in harness_args]
            if res["error"] and not res["turns"] and n == 1 and re.search(r"provider|model", res["error"], re.I):
                print(f"    pi couldn't use the local server. If it says the provider or model is unknown, this pi\n"
                      f"    may not read PI_CODING_AGENT_DIR; updating it should help:  {UPDATE_PI}")
            time.sleep(1.0)  # let the server print its last timing lines
            timing = parse_timings(server.since(mark)) if server else {"source": None}
            if not timing.get("source"):
                m_after = read_metrics(base)
                if m_before and m_after:
                    timing = timings_from_metrics(m_before, m_after)
            out_rel = f"{RESULTS_SUBDIR}/{run_id}/{p['id']}"
            out_dir = post / out_rel
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "output.txt").write_text(res["answer"], encoding="utf-8")
            thinking_rel = None
            if res["thinking"] and cfg.get("publish_thinking", True):
                (out_dir / "thinking.txt").write_text(res["thinking"], encoding="utf-8")
                thinking_rel = f"{out_rel}/thinking.txt"
            artifact = None
            found = find_artifact(p.get("kind"), pdir, res["answer"], started)
            if found:
                content, source = found
                fname = f"{p['id']}.{p.get('kind')}"
                (out_dir / fname).write_text(content, encoding="utf-8")
                artifact = {"file": f"{out_rel}/{fname}", "type": p.get("kind"), "source": source}
            status = "ok" if not res["error"] else ("timeout" if "time limit" in res["error"] else "error")
            if status == "ok" and p.get("kind") in KIND_EXT and not artifact:
                status = "no-output"
            result = {
                "prompt": p["id"], "status": status, "error": res["error"], "started": dt.datetime.fromtimestamp(started).astimezone().isoformat(timespec="seconds"),
                "wall_s": res["wall_s"], "turns": res["turns"], "tools_used": res["tools"], "usage": res["usage"],
                "requests": timing.get("requests"), "timing_source": timing.get("source"),
                "prefill": timing.get("prefill"), "decode": timing.get("decode"),
                "draft_acceptance": timing.get("draft_acceptance"), "per_request": timing.get("per_request"),
                "output": f"{out_rel}/output.txt", "output_chars": len(res["answer"]),
                "thinking": thinking_rel, "thinking_chars": len(res["thinking"]), "artifact": artifact,
            }
            run["results"] = [r for r in run["results"] if r["prompt"] != p["id"]] + [result]
            save_results(post, data)
            pf = (timing.get("prefill") or {}).get("tps")
            dc = (timing.get("decode") or {}).get("tps")
            print(f"    {status}: {fmt_secs(res['wall_s'])}, prefill {pf or '-'} tok/s, decode {dc or '-'} tok/s"
                  + (f", {artifact['type'].upper()} from {artifact['source']}" if artifact else "")
                  + (f"  ({res['error']})" if res["error"] else ""))
    finally:
        if server:
            print("  Stopping the server...")
            server.stop()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--setup", help="setup name(s) from data/llama.yaml, comma-separated (default: ask)")
    ap.add_argument("--prompts", help="prompt id(s) from prompts.yaml, comma-separated (default: ask)")
    ap.add_argument("--post", help="blog post folder name under content/blog/ (created if new)")
    ap.add_argument("--title", help="title for a new post")
    ap.add_argument("--tools", choices=sorted(TOOL_ARGS), help="tools pi may use: none, files (read/write/edit) or all")
    ap.add_argument("--models-dir", help="folder to run the llama command in")
    ap.add_argument("--yes", "-y", action="store_true", help="don't ask; use the defaults and remembered folders")
    ap.add_argument("--verbose", "-v", action="store_true", help="show the server's output while it runs")
    args = ap.parse_args()

    cfg = load_config()
    llama = load_yaml(LLAMA_YAML)
    prompts_all = (load_yaml(PROMPTS_YAML) or {}).get("prompts") or []
    for p in prompts_all:
        if not p.get("id") or not p.get("prompt"):
            sys.exit(f"Every prompt in {PROMPTS_YAML.name} needs an id and a prompt.")

    print("Local model tests  (Ctrl+C stops the current run; finished results are kept)")
    setups = choose_setups(llama, args)
    prompts = choose_prompts(prompts_all, args)
    post = choose_post(prompts, args)
    if not args.tools and not args.yes:
        opts = ["files: pi may read and write files in an empty test folder (no shell)",
                "none: answer in the chat only", "all: pi's default tools, including the shell"]
        keys = ["files", "none", "all"]
        default = keys.index(cfg.get("tools", "files")) + 1 if cfg.get("tools") in keys else 1
        args.tools = keys[pick_one("Which tools may the model use?", opts, default)]
        cfg["tools"] = args.tools
    pi_cmd = find_pi(cfg)
    ver = pi_version(pi_cmd)
    print(f"\nHarness: pi {ver or '(version unknown)'}  ->  {' '.join(pi_cmd)}")
    print(f"Results: {post.relative_to(ROOT)}/{RESULTS_SUBDIR}/results.json")

    add_missing_sections(post, prompts)
    try:
        for s in setups:
            run_setup(s, prompts, post, cfg, args, pi_cmd, ver)
    except KeyboardInterrupt:
        print("\nStopped. Results finished so far are saved.")
    save_config(cfg)
    print(f"\nDone. Preview with  hugo server -D  and open /blog/{post.name}/")


if __name__ == "__main__":
    main()
