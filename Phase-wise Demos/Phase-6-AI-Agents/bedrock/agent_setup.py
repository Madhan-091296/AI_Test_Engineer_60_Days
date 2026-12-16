"""Day 36: create a Bedrock Agent with an action group whose functions run on YOUR machine (RETURN_CONTROL).

Steps: create agent -> wait -> create action group -> prepare -> wait -> create alias -> wait -> save ids.
Prerequisites (see bedrock/iam/): an IAM role the agent assumes, with permission to invoke the model.
    AGENT_ROLE_ARN=arn:aws:iam::<account>:role/qa-copilot-agent-role
    BEDROCK_AGENT_MODEL=<foundation model id or inference profile id supported by Bedrock Agents>
    AWS_REGION=us-east-1
Run:  python -m bedrock.agent_setup        Then: python -m bedrock.agent_invoke      Finally: python -m bedrock.cleanup
"""
import json
import os
import time
from pathlib import Path

from bedrock.qa_actions import FUNCTIONS

IDS_FILE = Path(__file__).resolve().parent / "agent_ids.json"
AGENT_NAME = "qa-copilot-agent"
INSTRUCTION = (
    "You are a QA release assistant for the Sauce Demo store. Use the actions to look up known bugs, the release "
    "exit criteria and checkout totals. Base every answer on action results; never invent bug ids or numbers. "
    "If information is missing, say so."
)


def agent_client():
    import boto3
    return boto3.client("bedrock-agent", region_name=os.getenv("AWS_REGION", "us-east-1"))


def create_agent_params(model: str, role_arn: str) -> dict:
    return {"agentName": AGENT_NAME, "foundationModel": model, "instruction": INSTRUCTION,
            "agentResourceRoleArn": role_arn, "idleSessionTTLInSeconds": 600,
            "description": "Course demo agent: known bugs, exit criteria, checkout totals"}


def action_group_params(agent_id: str) -> dict:
    return {"agentId": agent_id, "agentVersion": "DRAFT", "actionGroupName": "qa-actions",
            "description": "QA lookups and calculations",
            "actionGroupExecutor": {"customControl": "RETURN_CONTROL"},   # or {"lambda": "<function arn>"}
            "functionSchema": {"functions": FUNCTIONS}, "actionGroupState": "ENABLED"}


def wait_for(get_status, wanted: set[str], timeout: int = 180) -> str:
    started = time.time()
    while time.time() - started < timeout:
        status = get_status()
        print("   status:", status)
        if status in wanted:
            return status
        if status.endswith("FAILED"):
            raise RuntimeError(f"Bedrock reported {status}")
        time.sleep(5)
    raise TimeoutError(f"Still not in {wanted} after {timeout} s")


def main():
    client = agent_client()
    model, role = os.environ["BEDROCK_AGENT_MODEL"], os.environ["AGENT_ROLE_ARN"]

    print("1. create agent")
    agent_id = client.create_agent(**create_agent_params(model, role))["agent"]["agentId"]
    wait_for(lambda: client.get_agent(agentId=agent_id)["agent"]["agentStatus"], {"NOT_PREPARED"})

    print("2. create action group (functions run locally via RETURN_CONTROL)")
    client.create_agent_action_group(**action_group_params(agent_id))

    print("3. prepare agent (builds the DRAFT version)")
    client.prepare_agent(agentId=agent_id)
    wait_for(lambda: client.get_agent(agentId=agent_id)["agent"]["agentStatus"], {"PREPARED"})

    print("4. create alias (a stable name your app invokes)")
    alias_id = client.create_agent_alias(agentId=agent_id, agentAliasName="live")["agentAlias"]["agentAliasId"]
    wait_for(lambda: client.get_agent_alias(agentId=agent_id, agentAliasId=alias_id)["agentAlias"]["agentAliasStatus"],
             {"PREPARED"})

    IDS_FILE.write_text(json.dumps({"agentId": agent_id, "agentAliasId": alias_id}, indent=2), encoding="utf-8")
    print(f"Saved {IDS_FILE.name}: agent {agent_id}, alias {alias_id}")


if __name__ == "__main__":
    main()
