"""Structured outputs (Module 1): every AI feature returns a validated object, never free text to parse."""
from typing import Literal

from pydantic import BaseModel, Field


class Question(BaseModel):
    topic: str
    question: str
    blocking: bool = Field(description="True if development cannot start without the answer")


class RequirementAnalysis(BaseModel):
    explicit_rules: list[str]
    ambiguities: list[str]
    missing_scenarios: list[str]
    questions: list[Question]


class TestCase(BaseModel):
    __test__ = False   # tell pytest this is not a test class
    id: str
    title: str
    preconditions: str
    steps: list[str]
    expected_result: str
    priority: Literal["High", "Medium", "Low"]
    type: Literal["Positive", "Negative", "Boundary", "Edge", "Security", "Accessibility"]
    source: str = Field(description="Requirement id or knowledge chunk the case is based on")


class TestSuite(BaseModel):
    __test__ = False
    test_cases: list[TestCase]
    questions: list[str]


class GroundedAnswer(BaseModel):
    answer: str
    cited_chunk_ids: list[str]
    enough_context: bool


class BugReport(BaseModel):
    title: str
    environment: str
    steps: list[str]
    expected: str
    actual: str
    severity: Literal["Critical", "Major", "Minor", "Trivial"]
    severity_reason: str
    missing_information: list[str]


class GeneratedTest(BaseModel):
    filename_slug: str = Field(description="lowercase_with_underscores, no extension")
    code: str


class ConditionCheck(BaseModel):
    condition: str
    covered: bool


class CoverageVerdict(BaseModel):
    conditions: list[ConditionCheck]
    invented_rules: list[str]


class JudgeVerdict(BaseModel):
    reasoning: str
    score: int = Field(description="1 to 5, using the rubric")
