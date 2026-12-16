"""Day 36: Amazon Bedrock's Converse API with boto3: a chat call, then a tool-use loop.

Prerequisites: AWS account, `aws configure` (or SSO), model access enabled in the Bedrock console for your region,
and the exact model id or inference profile id from the console's model catalog:
    set BEDROCK_MODEL_ID=<id from the console>     AWS_REGION=us-east-1   (PowerShell: $env:BEDROCK_MODEL_ID="...")
Run:  python -m bedrock.converse_basics
"""
import json
import os

from bedrock.qa_actions import FUNCTIONS, run_action


def runtime_client():
    import boto3
    return boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "us-east-1"))


def tool_config() -> dict:
    """Convert our action list to Converse toolSpecs (JSON Schema per tool)."""
    tools = []
    for f in FUNCTIONS:
        props = {n: {"type": p["type"], "description": p["description"]} for n, p in f["parameters"].items()}
        required = [n for n, p in f["parameters"].items() if p.get("required")]
        tools.append({"toolSpec": {"name": f["name"], "description": f["description"],
                                   "inputSchema": {"json": {"type": "object", "properties": props,
                                                            "required": required}}}})
    return {"tools": tools}


def chat(client, model_id: str, question: str) -> str:
    response = client.converse(
        modelId=model_id,
        system=[{"text": "You are a concise QA assistant."}],
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"maxTokens": 1000},
    )
    usage = response["usage"]
    print(f"  tokens in/out: {usage['inputTokens']}/{usage['outputTokens']}, latency {response['metrics']['latencyMs']} ms")
    return response["output"]["message"]["content"][0]["text"]


def tool_loop(client, model_id: str, question: str, max_steps: int = 6) -> str:
    """The agent loop with Converse: run every toolUse block, return all toolResults in one user message."""
    messages = [{"role": "user", "content": [{"text": question}]}]
    for _ in range(max_steps):
        response = client.converse(modelId=model_id, messages=messages, toolConfig=tool_config(),
                                   system=[{"text": "Use the tools for facts. Never invent bug ids."}],
                                   inferenceConfig={"maxTokens": 2000})
        message = response["output"]["message"]
        messages.append(message)
        if response["stopReason"] != "tool_use":
            return "".join(block.get("text", "") for block in message["content"])
        results = []
        for block in message["content"]:
            if "toolUse" in block:
                use = block["toolUse"]
                output = run_action(use["name"], use["input"])
                print(f"  tool {use['name']}({json.dumps(use['input'])}) -> {output[:80]}")
                results.append({"toolResult": {"toolUseId": use["toolUseId"], "content": [{"text": output}]}})
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached."


if __name__ == "__main__":
    client, model_id = runtime_client(), os.environ["BEDROCK_MODEL_ID"]
    print("Chat:", chat(client, model_id, "In one sentence: what is regression testing?"))
    print("Tools:", tool_loop(client, model_id, "Are there Critical bugs for error_user, and may we release? "
                                                "Also what is the total for items 29.99 and 9.99?"))
