"""Pick the chat model for the LangChain / LangGraph demos. The rest of the code does not care which one.

  PROVIDER=anthropic (default)  -> ChatAnthropic, credentials from `ant auth login` or ANTHROPIC_API_KEY
  PROVIDER=bedrock              -> ChatBedrockConverse, AWS credentials (aws configure / SSO), BEDROCK_MODEL_ID
"""
import os


def chat_model():
    provider = os.getenv("PROVIDER", "anthropic")
    if provider == "bedrock":
        from langchain_aws import ChatBedrockConverse
        return ChatBedrockConverse(
            model_id=os.environ["BEDROCK_MODEL_ID"],          # copy the exact id from the Bedrock console
            region_name=os.getenv("AWS_REGION", "us-east-1"),
            max_tokens=4000,
        )
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(model=os.getenv("ANTHROPIC_MODEL", "claude-opus-5-5"), max_tokens=8000)
