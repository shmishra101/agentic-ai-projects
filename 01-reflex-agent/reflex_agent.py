"""A small tool-calling agent for simulated IT support incidents."""

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-6-luna"
ENV_FILE = Path(__file__).resolve().with_name(".env")

SYSTEM_PROMPT = (
    "You are a Level 1 IT responder. Investigate server issues using the "
    "available tools. If CPU or memory usage is above 90%, restart the service. "
    "If logs show a critical dependency error that a restart will not fix, "
    "escalate the issue to an engineer."
)

SERVER_METRICS = {
    "payment-server-01": {"cpu": "98%", "memory": "40%", "status": "Warning"},
    "db-node-02": {"cpu": "12%", "memory": "60%", "status": "Healthy"},
    "auth-service-03": {"cpu": "45%", "memory": "95%", "status": "Critical"},
    "search-index-09": {"cpu": "10%", "memory": "15%", "status": "Error"},
    "frontend-node-04": {"cpu": "25%", "memory": "30%", "status": "Healthy"},
}

SERVER_LOGS = {
    "payment-server-01": [
        "[INFO] Request received /pay/v1",
        "[WARN] CPU threshold exceeded 90%",
        "[WARN] Thread pool exhaustion",
        "[CRITICAL] Process hung, not accepting new connections",
        "[ERROR] Timeout waiting for thread",
    ],
    "db-node-02": [
        "[INFO] Backup started",
        "[INFO] Backup completed successfully",
        "[INFO] User query executed in 12ms",
        "[INFO] Health check: OK",
        "[INFO] Replication sync active",
    ],
    "auth-service-03": [
        "[INFO] Token validated user_882",
        "[WARN] Garbage collection taking too long (>5s)",
        "[ERROR] java.lang.OutOfMemoryError: Java heap space",
        "[CRITICAL] Application crashing due to memory leak",
        "[INFO] Restarting context...",
    ],
    "search-index-09": [
        "[INFO] Indexing started",
        "[ERROR] Connection refused: elastic-cluster-main:9200",
        "[ERROR] Failed to write document ID 4432",
        "[CRITICAL] Dependency Unreachable: Search Engine is down",
        "[ERROR] Retrying in 30s...",
    ],
    "frontend-node-04": [
        "[INFO] GET /home 200 OK",
        "[INFO] GET /assets/logo.png 200 OK",
        "[INFO] GET /login 200 OK",
        "[INFO] GET /api/v1/status 200 OK",
        "[INFO] Health check passed",
    ],
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_server_health",
            "description": "Check the current CPU and memory usage of a server.",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "description": "The server ID, such as payment-server-01.",
                    }
                },
                "required": ["server_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_recent_logs",
            "description": "Retrieve recent log entries from a server.",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "description": "The server ID.",
                    },
                    "lines": {
                        "type": "integer",
                        "description": "The maximum number of log lines to return.",
                    },
                },
                "required": ["server_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "restart_service",
            "description": "Restart a service on the specified server.",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "description": "The server ID.",
                    }
                },
                "required": ["server_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_engineer",
            "description": "Create a ticket for an issue requiring human assistance.",
            "parameters": {
                "type": "object",
                "properties": {
                    "summary": {
                        "type": "string",
                        "description": "A summary of the issue to escalate.",
                    }
                },
                "required": ["summary"],
            },
        },
    },
]


def create_client() -> OpenAI:
    """Create the OpenRouter client using the project environment file."""
    load_dotenv(ENV_FILE)
    api_key = os.getenv("OPENAI_ROUTER_KEY")
    if not api_key:
        raise ValueError(
            f"Set OPENAI_ROUTER_KEY in the environment or in {ENV_FILE}."
        )

    return OpenAI(base_url=BASE_URL, api_key=api_key)


def get_server_health(server_id: str) -> str:
    """Return CPU and memory usage for a simulated server."""
    print(f"-> TOOL: Checking health for {server_id}...")
    result = SERVER_METRICS.get(
        server_id, {"error": "Server not found. Check the ID."}
    )
    return json.dumps(result)


def fetch_recent_logs(server_id: str, lines: int = 5) -> str:
    """Return the most recent simulated log lines for a server."""
    print(f"-> TOOL: Fetching last {lines} log lines for {server_id}...")
    default_logs = ["[INFO] System stable", "[INFO] Heartbeat signal received"]
    logs = SERVER_LOGS.get(server_id, default_logs)
    return json.dumps({"logs": logs[-lines:] if lines > 0 else []})


def restart_service(server_id: str) -> str:
    """Simulate restarting a service and return a JSON result."""
    print(f"-> TOOL: Restarting service for {server_id}...")
    return json.dumps(
        {"status": "success", "message": "Server restarted successfully"}
    )


def escalate_to_engineer(summary: str) -> str:
    """Simulate creating an escalation ticket and return a JSON result."""
    print(f"-> TOOL: Escalating to human with summary: {summary}")
    return json.dumps(
        {"status": "success", "message": "Ticket created successfully"}
    )


AVAILABLE_FUNCTIONS = {
    "get_server_health": get_server_health,
    "fetch_recent_logs": fetch_recent_logs,
    "restart_service": restart_service,
    "escalate_to_engineer": escalate_to_engineer,
}


def run_it_agent(client: OpenAI, user_issue: str) -> None:
    """Investigate an incident and execute requested tools until answered."""
    print(f"\n--- New Incident: {user_issue} ---")
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_issue},
    ]

    while True:
        print("\n[AI Thinking...]")
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        response_message = response.choices[0].message
        messages.append(response_message)

        if not response_message.tool_calls:
            print(f"\n[FINAL RESPONSE]: {response_message.content}")
            return

        for tool_call in response_message.tool_calls:
            function = AVAILABLE_FUNCTIONS.get(tool_call.function.name)
            if function is None:
                tool_result = json.dumps(
                    {"error": f"Unknown tool: {tool_call.function.name}"}
                )
            else:
                arguments = json.loads(tool_call.function.arguments)
                tool_result = function(**arguments)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_call.function.name,
                    "content": tool_result,
                }
            )


def main() -> None:
    """Run the sample incident scenarios."""
    client = create_client()
    scenarios = [
        "The payment-server-01 is extremely slow and timing out.",
        "Something is wrong with db-node-02.",
        "Users are reporting login failures on auth-service-03.",
        "Search isn't working. Can you check search-index-09?",
        "Check frontend-node-04 just to be safe.",
    ]

    for index, scenario in enumerate(scenarios):
        if index in {3, 4}:
            print("\n" + "=" * 50 + "\n")
        run_it_agent(client, scenario)


if __name__ == "__main__":
    main()
