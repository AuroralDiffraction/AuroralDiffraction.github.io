# Model tests

`run_tests.py` tests your local models on a set of prompts and puts the results in a blog post:
the prefill and decode speed, the settings, and what each model made (SVG pictures, HTML scenes,
or the plain answer).

## What you need

- Python 3.9 or newer, with PyYAML: `python -m pip install pyyaml`
- [pi](https://pi.dev/), the coding agent used as the test harness:
  `npm install -g @earendil-works/pi-coding-agent`
- llama.cpp, and the model setups in `data/llama.yaml` (the same ones the home page shows)

## Run it

From the repo folder:

```powershell
python tools/model-tests/run_tests.py
```

It asks, in order:

1. **Which setups** from `data/llama.yaml` to test (several at once is fine; they run one after another).
2. **Which prompts** from `prompts.yaml`.
3. **Which post**: a new one (it asks for a title and makes `content/blog/<name>/index.md` from
   `post-template.md`, as a draft), or a post that already has results, to add to it.
4. **Which tools** the model may use in pi: `files` (read, write and edit files in an empty test
   folder; the default), `none` (answer in the chat only) or `all` (pi's defaults, including the shell).
5. **Where the model files are**: the folder the `llama serve` command runs in, because the
   commands use file names like `-m "model.gguf"`. Remembered per setup and machine.

Then, for each setup, it starts the command exactly as written in `data/llama.yaml` (its
`command:`, or the file named by `commandFile:`, minus `#` comment lines), waits until
the model has loaded, sends each prompt to pi, shows live progress, and stops the server at the end.
Results are saved after every prompt, so stopping with `Ctrl+C` keeps what's finished.

Testing the same setup again in the same post replaces its earlier results (it asks first).

Without questions, e.g. for a repeat run:

```powershell
python tools/model-tests/run_tests.py --setup "Qwen4 35B A3B" --prompts pelican-svg --post local-model-tests --yes
```

`--help` lists all options. `--verbose` shows the server's own output.

## What it measures and keeps

| On the page | Where it comes from |
|---|---|
| Prefill (tok/s and tokens) | llama.cpp's `prompt eval time = … ms / … tokens` log lines, summed over every request pi made for the prompt |
| Decode (tok/s and tokens) | llama.cpp's `eval time = …` lines, the same way |
| Time | wall-clock time from sending the prompt to pi's last event |
| Requests | how many requests the prompt needed (an agent may call the model several times, e.g. after writing a file) |
| Draft acceptance | llama.cpp's speculative decoding lines, when there are any |
| Settings | the command from `data/llama.yaml`, the server flags read from it, the sampling settings and context size the server reports (`/props`), the llama.cpp build, pi's version and the tools allowed |
| The picture or scene | an `.svg`/`.html` file the model wrote in its test folder; otherwise the first matching code block in its answer |
| Answer and thinking | pi's final answer and the model's reasoning text |

If a server is already running on the setup's port, the script offers to use it instead of
starting one. Its log can't be read then, so speeds come from `/metrics`, which only works if
that server was started with `--metrics`.

## Files

```
tools/model-tests/
├── run_tests.py         the script
├── prompts.yaml         the prompts (id, title, kind: svg | html | text, prompt)
├── post-template.md     the text of a new results post
├── config.local.json    remembered folders and options (made on first run, not in git)
└── work/                scratch: per-run test folders, server logs, pi's raw events (not in git)

content/blog/<post>/
├── index.md             your text, with {{< model-tests … >}} where results go
└── model-tests/
    ├── results.json     everything the page shows
    └── <setup>-<date>/<prompt>/   output.txt, thinking.txt, <prompt>.svg or .html
```

## Adding prompts

Add an entry to `prompts.yaml`:

```yaml
  - id: bouncing-balls
    title: "Canvas: balls bouncing in a spinning hexagon"
    kind: html
    prompt: |
      Write a single HTML file ...
```

Next time you run the script on a post, it adds a section for every new prompt to the post
(above the `<!-- model-tests:end -->` line).

## Showing results in a post

```markdown
{{< model-tests summary="true" >}}         table: every model and prompt with speeds and time
{{< model-tests prompt="pelican-svg" >}}   one prompt: its text and a card per model
{{< model-tests prompt="dragonrider-aerie" runs="Qwen4 35B A3B" height="700" >}}
```

`runs` limits it to some setups (names as in `data/llama.yaml`); `height` sets the height of
HTML scenes (default 600). HTML made by a model runs in a sandboxed frame, cut off from the rest
of the site; SVGs are shown as images.

## config.local.json

Made on the first run. Things you may want to change by hand:

| Key | Default | What it does |
|---|---|---|
| `executables` | `{}` | Map a command name to a program, e.g. `{"llama": "C:/llama.cpp/llama.exe"}`, if it's not on PATH |
| `pi_command` | found automatically | How to start pi, e.g. `["node", "C:/Users/me/AppData/Roaming/npm/node_modules/@earendil-works/pi-coding-agent/dist/cli.js"]` |
| `pi_reasoning` | `true` | Tells pi the model thinks, so it reads the reasoning text |
| `pi_thinking` | `null` | Passes `--thinking <level>` to pi; leave null when the effort is set in the server command |
| `max_tokens` | context size | Longest answer pi asks for |
| `server_start_timeout` | `900` | Seconds to wait for a model to load |
| `prompt_timeout` | `7200` | Seconds before one prompt is stopped |
| `publish_thinking` | `true` | Copy the reasoning text into the post |

On Windows, pi's `pi.cmd` wrapper would pass prompts through `cmd.exe`, which breaks quotes and
line breaks, so the script runs pi's JavaScript file with `node` directly when it can find it.
