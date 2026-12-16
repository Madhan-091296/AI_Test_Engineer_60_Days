"""The ONE gateway to the model (Module 1). Every feature calls an LLM object, never the SDK directly, so:
- prompts, models, cost and latency are logged in one place (tracing),
- refusals are handled in one place,
- tests can swap in a FakeLLM with the same methods (see tests/fakes.py),
- the provider can change (Claude API or Amazon Bedrock) without touching any feature.
Credentials: `ant auth login` or ANTHROPIC_API_KEY; for Bedrock, your normal AWS credentials. Never in code."""
from pydantic import BaseModel

from copilot import config, prompt_store
from copilot.tracing import Tracer

FALLBACK_CAPABLE = {"claude-opus-5-5", "claude-sonnet-5-5"}


class LLM:
    def __init__(self, tracer: Tracer | None = None, client=None):
        self.tracer = tracer or Tracer()
        self._client = client

    @property
    def client(self):
        if self._client is None:
            import anthropic   # imported lazily so offline code and tests never need it
            if config.PROVIDER == "bedrock":
                # Same Messages API on Amazon Bedrock (pip install "anthropic[bedrock]")
                self._client = anthropic.AnthropicBedrockMantle(aws_region=config.AWS_REGION)
            else:
                self._client = anthropic.Anthropic()
        return self._client

    @staticmethod
    def _use_fallbacks(model: str) -> bool:
        # server-side refusal fallbacks are a Claude API feature; not available on Bedrock
        return config.PROVIDER == "anthropic" and model in FALLBACK_CAPABLE

    def _account(self, span: dict, model: str, response):
        usage = response.usage
        span.update(model=model, provider=config.PROVIDER, input_tokens=usage.input_tokens, output_tokens=usage.output_tokens,
                    cost_usd=config.cost_usd(model, usage.input_tokens, usage.output_tokens),
                    stop_reason=response.stop_reason)

    def text(self, feature: str, prompt_name: str, user: str, *, model: str | None = None,
             max_tokens: int = 4000, effort: str = "low", **values) -> str:
        """Free-text answer. Returns '[REFUSED]' if the model declines."""
        model = model or config.MODEL
        version, system = prompt_store.render(prompt_name, **values)
        with self.tracer.span(feature, prompt=prompt_name, prompt_version=version) as span:
            kwargs = dict(model=config.provider_model_id(model), max_tokens=max_tokens, system=system,
                          messages=[{"role": "user", "content": user}], output_config={"effort": effort})
            if self._use_fallbacks(model):
                # if this model declines, the API retries on a fallback model inside the same call
                response = self.client.beta.messages.create(
                    **kwargs, betas=["server-side-fallback-2026-07-01"], fallbacks="default")
            else:
                response = self.client.messages.create(**kwargs)
            self._account(span, model, response)
        if response.stop_reason == "refusal":
            return "[REFUSED]"
        return "".join(b.text for b in response.content if b.type == "text")

    def structured(self, feature: str, prompt_name: str, user: str, schema: type[BaseModel], *,
                   model: str | None = None, max_tokens: int = 16000, effort: str = "low", **values):
        """Schema-validated object (or None if the model declines)."""
        model = model or config.MODEL
        version, system = prompt_store.render(prompt_name, **values)
        with self.tracer.span(feature, prompt=prompt_name, prompt_version=version) as span:
            response = self.client.messages.parse(
                model=config.provider_model_id(model), max_tokens=max_tokens, system=system, output_format=schema,
                messages=[{"role": "user", "content": user}], output_config={"effort": effort})
            self._account(span, model, response)
        return None if response.stop_reason == "refusal" else response.parsed_output

    def tool_step(self, feature: str, system: str, messages: list, tools: list, *,
                  model: str | None = None, max_tokens: int = 8000, effort: str = "low"):
        """One turn of an agent loop. The caller runs the tools and appends results."""
        model = model or config.MODEL
        with self.tracer.span(feature, prompt="agent") as span:
            response = self.client.messages.create(model=config.provider_model_id(model), max_tokens=max_tokens,
                                                   system=system, tools=tools, messages=messages,
                                                   output_config={"effort": effort})
            self._account(span, model, response)
        return response
