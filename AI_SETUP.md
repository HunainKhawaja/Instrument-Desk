### Start without an API key

Ask Desk starts in **Built-in help** mode. It explains how to use the selected
method, its input fields, its last result and common errors. These are programmed
guide answers, not a language model. The calculator and guide work offline after
the Python packages have been installed.

### Connect a provider when you are ready

Groq and Grok are different services. Use the provider that matches your API key.
The account must have access to the chosen model and enough API quota or credit.
A subscription to a provider's chat website does not necessarily include API usage.

| Select in Ask Desk | Get an API key | Configuration name | Default model |
| --- | --- | --- | --- |
| Groq | [Groq console](https://console.groq.com/keys) | `GROQ_API_KEY` | `openai/gpt-oss-20b` |
| DeepSeek | [DeepSeek platform](https://platform.deepseek.com/api_keys) | `DEEPSEEK_API_KEY` | `deepseek-flash` |
| Grok (xAI) | [xAI console](https://console.x.ai/) | `XAI_API_KEY` | `grok-4.7` |

1. Stop the running app with **Ctrl+C** in its command window.
2. Open the project's `.streamlit` folder. Copy `secrets.example.toml` and name
   the copy **`secrets.toml`**. Keep it inside that same folder.
3. Open `secrets.toml` in a text editor. Fill in only your chosen provider's
   key, inside quotation marks. Leave the other keys empty.
4. Save the file and restart with **Start-Instrument-Desk.cmd**.
5. Open a method. Click the green help-mode badge in **Ask Desk**, select your provider and send
   a question. A successful response is labelled with that provider's name.

For example, a DeepSeek-only file looks like this. Replace the placeholder
locally; do not paste an API key into the calculator chat.

```toml
DEEPSEEK_API_KEY = "paste-your-key-here"
DEEPSEEK_MODEL = "deepseek-flash"
```

On Windows, enable **File name extensions** in File Explorer so the name is
`secrets.toml`, not `secrets.toml.txt`. The key stays on the Python server and
is sent only in the matching provider's authentication header.
Keep this file out of shared ZIPs and GitHub; `.gitignore` excludes it.

Environment variables with the same names also work and take precedence over
`secrets.toml`. This app does not automatically load a `.env` file.
On Streamlit Community Cloud, put these TOML settings in the app's Secrets
settings. Use provider spending limits before sharing a deployment; the built-in
per-session request limit is not a site-wide billing cap or authentication system.

### What the assistant knows

On each question, the server sends the app's guide, selected method, field
descriptions, last calculated inputs, result/metrics or error, and the last five
working rows. Large entries are shortened. It also sends up to six recent chat
messages from the same worksheet conversation. It does not see unsubmitted edits,
your files, portal, other browser tabs, or API keys as chat context.

This is context supplied with the request; no model training or document database
is needed for this small app. The guide uses `catalog.py`, so method names,
examples and assumptions match the calculator. When the calculation or provider
changes, the panel starts a fresh conversation. Chat is held in the browser's
Streamlit session and is not written to an app database.

The AI explains and suggests inputs. It does not execute code, edit your fields
or calculate answers in place of the numerical routines. Press **Calculate** (or **Calculate Root**)
to obtain an actual calculator result. Check AI explanations against the working
table and method notes. The chosen provider processes the sent content under its
own policies. The Grok integration requests `store=false` for response storage;
this is not a guarantee about every form of provider logging or retention.

### If the AI is unavailable

- **No configured key:** the built-in guide answers instead.
- **Invalid key / no model access:** check the selected provider and key.
- **Credit or rate limit:** check the provider console or try again later.
- **Model unavailable:** update `GROQ_MODEL`, `DEEPSEEK_MODEL` or `XAI_MODEL`
  to a compatible model available to your account, then restart.
- **Connection problem or timeout:** the guide stays usable; no automatic
  paid retry is made.

Questions are limited to 1600 characters. Responses and chat history are bounded.
There is a five-second gap and a 30-request hourly limit per browser session for
cloud calls. Clearing chat does not reset that limit. The built-in guide remains
available. The app labels every fallback so you can tell whether a reply came
from the guide or an AI provider.

Integration checks use mocked provider responses; a real end-to-end API check
still needs your own working key. Default models were checked against official
documentation on 10 November 2026 and may change.

Official setup references: [Groq](https://console.groq.com/docs/quickstart),
[DeepSeek](https://api-docs.deepseek.com/),
[Grok](https://docs.x.ai/developers/quickstart).
