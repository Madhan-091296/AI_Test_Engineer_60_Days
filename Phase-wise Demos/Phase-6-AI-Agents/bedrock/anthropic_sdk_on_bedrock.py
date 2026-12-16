"""Day 36: the SAME Anthropic Messages API code, running on Amazon Bedrock.

The Anthropic Python SDK has a Bedrock client; after creating it, `messages.create` works as on the Claude API.
Bedrock model ids take an `anthropic.` prefix. AWS credentials come from your normal AWS setup.
Run:  python -m bedrock.anthropic_sdk_on_bedrock
"""
import os

from anthropic import AnthropicBedrockMantle

client = AnthropicBedrockMantle(aws_region=os.getenv("AWS_REGION", "us-east-1"))

response = client.messages.create(
    model=os.getenv("BEDROCK_ANTHROPIC_MODEL", "anthropic.claude-opus-5-5"),
    max_tokens=1000,
    messages=[{"role": "user", "content": "List 3 boundary values for an age field that accepts 18 to 60."}],
)
print("".join(b.text for b in response.content if b.type == "text"))
print("tokens:", response.usage.input_tokens, response.usage.output_tokens)
