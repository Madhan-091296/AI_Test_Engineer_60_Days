"""One place for model settings and the Claude client (Day 30).
Credentials come from `ant auth login` or the ANTHROPIC_API_KEY environment variable; never from code."""
import anthropic

MODEL = "claude-opus-5-5"          # main model for agents and generation
SMALL_MODEL = "claude-haiku-5-5"   # cheaper model for simple jobs (summaries, checks)

_client = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def text_of(response) -> str:
    """Join the text blocks of a response (responses can also contain thinking and tool blocks)."""
    return "".join(block.text for block in response.content if block.type == "text")


def usage_tokens(response) -> int:
    return response.usage.input_tokens + response.usage.output_tokens
