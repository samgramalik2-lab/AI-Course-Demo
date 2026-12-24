# AI Course Demo: connect to Qwen or Claude

Connect to a self-hosted Qwen model from your terminal, then from Python. You need the **server address** and **API key** shared with you. Steps 1 to 5 are for Mac and Linux. On Windows, go to [Windows steps](#windows-steps-powershell). To use Anthropic's Claude instead of (or as well as) Qwen, see [Use Claude](#use-claude-windows-powershell).

```
AI-Course-Demo/
├── .env.example     template for your settings
├── .env             your settings and keys (you create this; Git ignores it)
├── qwen.py          the shared connection to Qwen
├── claude.py        the shared connection to Claude
├── llm.py           picks Qwen or Claude for chat.py
├── check.py         tests the Qwen connection
├── check_claude.py  tests the Claude connection
├── chat.py          a simple terminal chat (Qwen or Claude)
├── tests/           automatic tests (no keys or network needed)
├── claude-qwen      optional: runs Claude Code on Qwen
└── pyproject.toml   the Python packages needed
```

## Step 1: Get the code

```bash
git clone https://github.com/biplob819/AI-Course-Demo.git
cd AI-Course-Demo
```

## Step 2: Add your settings

```bash
cp .env.example .env
nano .env
```

Fill in `QWEN_BASE_URL` and `QWEN_API_KEY`, with no spaces around `=`. The address stops **before** `/chat/completions`, for example `http://SERVER_IP:443/api1`. In nano, press Ctrl+O then Enter to save, and Ctrl+X to exit.

## Step 3: Call Qwen without any code

Load your settings into this terminal window, then send a question:

```bash
set -a; source .env; set +a

curl -sS --max-time 60 "$QWEN_BASE_URL/chat/completions" \
  -H "Authorization: Bearer $QWEN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"'"$QWEN_MODEL"'","messages":[{"role":"user","content":"Explain what a GPU does in simple terms"}],"max_tokens":200,"temperature":0.7}'
```

You should get JSON back. The answer is in `choices` → `message` → `content`. To see only the answer, install [jq](https://jqlang.org) and add `| jq -r '.choices[0].message.content'` to the end.

## Step 4: Call Qwen from Python

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs the Python packages for you. Then run:

```bash
uv run check.py
uv run chat.py
```

`check.py` should end with `Demo app: ready`. In the chat, type `exit` to stop.

## Step 5: Use Qwen in your own code

Create a file such as `my_app.py` in this folder and run it with `uv run my_app.py`:

```python
import qwen

reply = qwen.client().chat.completions.create(
    model=qwen.model(),
    messages=[{"role": "user", "content": "Give me three names for a coffee shop"}],
    max_tokens=200,
)
print(reply.choices[0].message.content)
```

## Windows steps (PowerShell)

Open **PowerShell** from the Start menu. You do not need WSL.

**1. Install Git and uv.** Then close PowerShell and open it again, so it can find them.

```powershell
winget install --id Git.Git -e --source winget
winget install --id astral-sh.uv -e --source winget
```

**2. Get the code**

```powershell
cd ~
git clone https://github.com/biplob819/AI-Course-Demo.git
cd AI-Course-Demo
```

**3. Add your settings.** Fill in `QWEN_BASE_URL` and `QWEN_API_KEY`, save, and close Notepad.

```powershell
Copy-Item .env.example .env
notepad .env
```

**4. Call Qwen without any code.** The first command loads your settings into this window. The rest send a question and print the answer.

```powershell
Get-Content .env | Where-Object { $_ -match '^[A-Z_]+=' } | ForEach-Object { $name, $value = $_ -split '=', 2; Set-Item "Env:$name" $value.Trim() }

$body = @{ model = $env:QWEN_MODEL; max_tokens = 200; messages = @(@{ role = "user"; content = "Explain what a GPU does in simple terms" }) } | ConvertTo-Json -Depth 5
$reply = Invoke-RestMethod -Method Post -Uri "$env:QWEN_BASE_URL/chat/completions" -Headers @{ Authorization = "Bearer $env:QWEN_API_KEY" } -ContentType "application/json" -Body $body -TimeoutSec 60
$reply.choices[0].message.content
```

**5. Call Qwen from Python**

```powershell
uv run check.py
uv run chat.py
```

`check.py` should end with `Demo app: ready`. In the chat, type `exit` to stop. Step 5 above (your own code) works the same on Windows.

## Use Claude (Windows PowerShell)

Claude is Anthropic's model. It runs on Anthropic's servers, so you need an account on the [Claude Console](https://platform.claude.com) with API credits. This is separate from a claude.ai chat account. Run these in PowerShell inside the `AI-Course-Demo` folder.

**1. Update the code and packages.** `uv sync` installs the new `anthropic` package listed in `pyproject.toml`.

```powershell
git pull
uv sync
```

**2. Give the code your credentials.** Pick one way:

- **Sign in, no key to copy (recommended).** Install Anthropic's `ant` command-line tool ([instructions](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)), then run `ant auth login`. A browser tab opens. Sign in to the Claude Console and approve. The code finds this sign-in by itself.
- **API key.** In the Console, create a key under **API keys**. Then open your settings with `notepad .env`, add a line `ANTHROPIC_API_KEY=` followed by your key, save, and close Notepad.

Your `.env` was made before Claude was added, so it has no Claude lines yet. Copy the `---- Claude ----` lines from `.env.example` into it if you want to change the model (`CLAUDE_MODEL`, default `claude-opus-5-5`) or make Claude the default (`LLM_PROVIDER=claude`).

**3. Check the connection.** It should end with `Claude: ready.`

```powershell
uv run check_claude.py
```

**4. Chat with Claude.** Type `exit` to stop. Without `--provider`, `chat.py` uses `LLM_PROVIDER` from `.env`, or Qwen if that is not set.

```powershell
uv run chat.py --provider claude
uv run chat.py --provider qwen
```

**5. Use Claude in your own code.** Save this as `my_claude_app.py` and run `uv run my_claude_app.py`:

```python
import claude

print(claude.ask("Give me three names for a coffee shop"))
```

On Mac or Linux the steps are the same: use `nano .env` instead of Notepad.

**About fallbacks.** If Claude's safety checks decline a request, the API retries it on another Claude model in the same call. You may then be billed for that model too. To turn this off, add `CLAUDE_FALLBACKS=off` to `.env`.

## Run the tests

The tests use fake clients, so they need no key, cost nothing and work offline:

```powershell
uv run pytest
```

## If something goes wrong

| What you see | What to do |
|---|---|
| `No Claude credentials found` | Add `ANTHROPIC_API_KEY` to `.env`, or run `ant auth login`. |
| `Claude rejected your credentials` | Check the key for a typo or extra space. If you signed in, run `ant auth login` again. |
| `credit balance is too low` | Add credits under **Billing** in the Claude Console. |
| `Claude model not found` | Check `CLAUDE_MODEL` in `.env`, or leave it empty for the default. |
| `No module named 'anthropic'` | Run `uv sync`. |
| `401` or `403` | Check `QWEN_API_KEY` for a typo or extra space. |
| `404` or `Not Found` | Check that `QWEN_BASE_URL` includes the path, such as `/api1`, and not `/chat/completions`. |
| Timeout or connection refused | The server may be off, or your network may be blocking it. |
| `Upstream failure` | The gateway may not support `stream=True`. Leave it out. |
| You changed `.env` but the direct call uses the old value | Load your settings again: `set -a; source .env; set +a` on Mac or Linux, or the `Get-Content .env` line on Windows. |
| `cd: no such file or directory` or `Cannot find path` | Run `git clone` first, or you may already be inside the folder. Check with `pwd`. |
| `winget`, `git` or `uv` is not recognized | Close and reopen PowerShell. If it still fails, install from [git-scm.com](https://git-scm.com/downloads/win) or the [uv site](https://docs.astral.sh/uv/getting-started/installation/). |

## Keep your key safe

Never commit `.env` or paste your keys into code, chat or screenshots. The code reads keys only from `.env` or your sign-in, and `.gitignore` keeps `.env` (and copies such as `env`) out of Git. If a key is ever leaked, delete it in the Claude Console (or ask for a new Qwen key) and make a new one. If the address starts with `http://`, traffic is not encrypted, so do not send private data.

## Optional: Claude Code on Qwen

`./claude-qwen` (Mac, Linux or WSL) runs Claude Code on your server, but only if the server has the Anthropic-style `/v1/messages` API with tool calling, and a context window of about 64,000 tokens or more. `check.py` tells you whether the API is there. Anthropic does not support running Claude Code on other models.
