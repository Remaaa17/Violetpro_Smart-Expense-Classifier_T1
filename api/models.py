"""Request and response shapes."""

import json
from typing import Annotated, Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from src.text import MAX_LENGTH

ExpenseText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_LENGTH)]


class PredictRequest(BaseModel):
    text: ExpenseText = Field(description="Expense text in Arabic, English or both", examples=["دفعت 100 جنيه في Starbucks"])
    use_llm: bool = Field(False, description="Ask the LLM when our model is not sure")
    voice: bool = Field(False, description="The text comes from speech recognition: with use_llm, also repair misheard words")


class BatchItem(BaseModel):
    id: Optional[str] = None
    text: ExpenseText


class BatchRequest(BaseModel):
    transactions: List[BatchItem] = Field(min_length=1, max_length=100)
    use_llm: bool = Field(False, description="Ask the LLM when our model is not sure. Only for 10 transactions or fewer")


class CategoryScore(BaseModel):
    category: str
    confidence: float


class Prediction(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    category: Optional[str] = Field(description="Final answer, or null if the sentence is not clear enough")
    message: Optional[str] = Field(description="Asks the user for more details when category is null, otherwise null")
    confidence: float = Field(description="Confidence of our model in model_category")
    model_category: str = Field(description="What our model chose, before any fallback")
    llm_status: Literal["not_needed", "confirmed", "corrected", "unclear", "unavailable", "disabled"]
    routed: bool = Field(description="True if a language-specific model gave the final answer")
    language: str
    original_text: str
    corrected_text: str
    corrections_made: List[str]
    spelling_source: Literal["none", "local", "llm"] = Field(description="Who corrected the spelling: our lists or the Qwen LLM")
    top_3_predictions: List[CategoryScore]
    processing_time_ms: float


class PredictResponse(BaseModel):
    success: bool = True
    data: Prediction


class MultiResponse(BaseModel):
    success: bool = True
    count: int
    expenses: List[Prediction]


class BatchResult(Prediction):
    id: Optional[str] = None


class BatchResponse(BaseModel):
    success: bool = True
    count: int
    results: List[BatchResult]


class AskRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)] = Field(
        examples=["Can I afford a 900 EGP jacket?"])
    facts: Dict[str, Any] = Field(description="This month's totals from the app. Never the texts of the expenses")

    @field_validator("facts")
    @classmethod
    def small(cls, facts):
        if len(json.dumps(facts)) > 5000:
            raise ValueError("too large")
        return facts


class AskResponse(BaseModel):
    success: bool = True
    answer: Optional[str] = Field(description="The LLM's answer, or null when it is not available")
    status: Literal["answered", "unavailable"]


class Health(BaseModel):
    status: str
    version: str
    llm_available: bool
    uptime_seconds: float
