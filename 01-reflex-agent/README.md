# Reflex Agent: IT Incident Responder

A small tool-calling agent that handles first-line IT incidents. Given a plain-English report, the model chooses which tools to call, reads the results, and repeats until it can answer.

## How it works

```
incident --> model --> tool calls? -- no --> final response
               ^            |
               |           yes
               |            v
               +------ run the tools
```

The system prompt sets the policy:

- CPU or memory above 90%: restart the service
- Critical dependency error that a restart won't fix: escalate to an engineer

| Tool | Purpose |
|---|---|
| `get_server_health` | Get CPU, memory, and status |
| `fetch_recent_logs` | Get the latest log lines |
| `restart_service` | Restart a service |
| `escalate_to_engineer` | Create a ticket |

All servers, logs, and actions are simulated, so nothing real is restarted.

## Run it

You need Python 3.10 or newer and an [OpenRouter](https://openrouter.ai) API key. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your key to .env
python reflex_agent.py
```

The script runs five incidents: an overloaded payment server, a healthy database, a service that is out of memory, a search outage, and a healthy frontend.

## Step-by-step notebook

[`reflex_agent.ipynb`](reflex_agent.ipynb) builds the same agent one step at a time, with explanations and saved results from a real run. You can read it on GitHub without running anything.

To run it yourself, finish the setup above, then:

```bash
pip install notebook
jupyter notebook reflex_agent.ipynb
```

## Limitations

- The model decides when to act, so results can vary between runs.
- The agent loop has no step limit.
- Restarts don't need approval, which a real system should require.
