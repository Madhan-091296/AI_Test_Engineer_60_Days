"""Delete the demo agent and its alias so nothing is left running in your AWS account.
Run:  python -m bedrock.cleanup
"""
import json

from bedrock.agent_setup import IDS_FILE, agent_client

if __name__ == "__main__":
    ids = json.loads(IDS_FILE.read_text(encoding="utf-8"))
    client = agent_client()
    client.delete_agent_alias(agentId=ids["agentId"], agentAliasId=ids["agentAliasId"])
    client.delete_agent(agentId=ids["agentId"], skipResourceInUseCheck=True)
    IDS_FILE.unlink()
    print(f"Deleted agent {ids['agentId']} and alias {ids['agentAliasId']}")
