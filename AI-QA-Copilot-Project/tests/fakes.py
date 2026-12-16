"""Test doubles: a FakeLLM with the same methods as copilot.llm.LLM, and a FakePage for browser tools.
This is how AI features are unit-tested: script the model's replies, test YOUR code around them."""
from types import SimpleNamespace


def usage(i=100, o=50):
    return SimpleNamespace(input_tokens=i, output_tokens=o)


def tool_use(name, input_, id_=None):
    return SimpleNamespace(type="tool_use", name=name, input=input_, id=id_ or f"tu_{name}")


def text_block(text):
    return SimpleNamespace(type="text", text=text)


def response(content, stop_reason="tool_use"):
    return SimpleNamespace(content=content, stop_reason=stop_reason, usage=usage())


class FakeLLM:
    """structured: {feature: object or callable(user) -> object}; tool_turns: list of scripted responses."""

    def __init__(self, structured=None, text=None, tool_turns=None):
        self.structured_replies = structured or {}
        self.text_replies = text or {}
        self.tool_turns = list(tool_turns or [])
        self.calls = []

    def structured(self, feature, prompt_name, user, schema, **kwargs):
        self.calls.append((feature, user))
        reply = self.structured_replies[feature]
        return reply(user) if callable(reply) else reply

    def text(self, feature, prompt_name, user, **kwargs):
        self.calls.append((feature, user))
        return self.text_replies[feature]

    def tool_step(self, feature, system, messages, tools, **kwargs):
        self.calls.append((feature, messages[-1]))
        return self.tool_turns.pop(0) if self.tool_turns else response([text_block("done")], "end_turn")


class FakeLocator:
    def __init__(self, page):
        self.page, self.first = page, self

    def fill(self, text, timeout=None):
        self.page.actions.append(("fill", text))

    def click(self, timeout=None):
        self.page.actions.append(("click",))

    def is_visible(self):
        return self.page.visible

    def count(self):
        return 1


class FakePage:
    def __init__(self, visible_text=True):
        self.actions, self.visible, self.url = [], visible_text, "https://www.saucedemo.com/"

    def goto(self, url):
        self.actions.append(("goto", url))
        self.url = url

    def title(self):
        return "Swag Labs"

    def inner_text(self, _):
        return "Products"

    def evaluate(self, _):
        return [{"tag": "input", "label": "Username", "locator": "#user-name"}]

    def locator(self, _):
        return FakeLocator(self)

    def get_by_text(self, *_args, **_kwargs):
        return FakeLocator(self)

    def wait_for_load_state(self):
        pass
