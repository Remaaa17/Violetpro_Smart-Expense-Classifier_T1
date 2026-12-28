"""Fast checks of the pipeline and the API, without calling Groq.  Run: python -m pytest tests"""

import json

import pytest
from fastapi.testclient import TestClient

from api import config
from api.main import app
from src.pipeline import SURE, ExpenseClassifierPipeline
from src.predict import predict
from src.spelling import correct_spelling
from src.text import detect_language, split_expenses
from tests.handwritten import load, load_all

CLEAR = "paid electricity bill"              # our model is sure
UNCLEAR = "دفعت 200 للراجل اللي صلح المواسير"              # it is not
RIGHT = "Utilities & Services"


@pytest.fixture
def pipe():
    return ExpenseClassifierPipeline()


def fake_llm(pipe, reply):
    """Replace Groq with a fixed reply (or an error) and count the calls."""
    calls = []

    def call(text):
        calls.append(text)
        if isinstance(reply, Exception):
            raise reply
        return reply if isinstance(reply, str) else json.dumps(reply)

    pipe.word_checker.client = None
    pipe.llm.client = object()
    pipe.llm._call = call
    return calls


@pytest.mark.parametrize("cases, lowest", [(load_all(), 0.95), (load("blind"), 0.93)])
def test_realistic_accuracy_does_not_drop(pipe, cases, lowest):
    right = sum(pipe.predict(text)["category"] == category for text, category in cases)
    assert right / len(cases) >= lowest


def test_llm_is_not_called_when_the_model_is_sure(pipe):
    calls = fake_llm(pipe, {"category": "Income"})
    result = pipe.predict(CLEAR, use_llm=True)
    assert result["confidence"] >= SURE
    assert (result["category"], result["llm_status"], calls) == (RIGHT, "not_needed", [])


def test_llm_corrects_an_unsure_model(pipe):
    calls = fake_llm(pipe, {"category": RIGHT, "corrected_text": UNCLEAR})
    result = pipe.predict(UNCLEAR, use_llm=True)
    assert (result["category"], result["llm_status"], len(calls)) == (RIGHT, "corrected", 1)
    assert result["model_category"] != RIGHT


@pytest.mark.parametrize("reply", [
    {"category": "Crypto"}, {"category": ["Income"]}, {}, [], "not json", TimeoutError("slow"),
])
def test_bad_llm_answers_never_reach_the_user(pipe, reply):
    fake_llm(pipe, reply)
    result = pipe.predict(UNCLEAR, use_llm=True)
    assert result["llm_status"] == "unavailable"
    assert result["category"] in pipe.model.categories
    assert result["message"] is None


def test_asks_for_details_when_the_llm_cannot_tell(pipe):
    fake_llm(pipe, {"category": None, "corrected_text": UNCLEAR})
    result = pipe.predict(UNCLEAR, use_llm=True)
    assert (result["category"], result["llm_status"]) == (None, "unclear")
    assert "تفاصيل" in result["message"]


@pytest.mark.parametrize("text", [
    "paid 200", "hello", "test", "123", "???", "I bought something", "spent money today",
    "دفعت 200", "دفعت فلوس", "اشتريت حاجة", "صرفت فلوس كتير",
])
def test_asks_for_details_when_nothing_says_what_was_paid_for(pipe, text):
    calls = fake_llm(pipe, {"category": "Income"})
    result = pipe.predict(text, use_llm=True)
    assert (result["category"], result["llm_status"], calls) == (None, "unclear", [])
    assert result["message"]


def test_asks_for_details_without_an_llm(pipe):
    result = pipe.predict("asdfgh")
    assert (result["category"], result["llm_status"]) == (None, "disabled")
    assert result["message"]


def test_the_message_is_in_the_language_of_the_user(pipe):
    assert "تفاصيل" in pipe.predict("دفعت 200")["message"]
    assert "details" in pipe.predict("paid 200")["message"]


def test_clear_sentences_are_never_stopped(pipe):
    def stopped(cases):
        return [text for text, _ in cases if pipe.predict(text)["category"] is None]

    assert stopped(load_all()) == []
    assert len(stopped(load("blind"))) <= 2  # without the LLM: the model knows no word in these two


def test_an_unclear_part_is_not_an_expense(pipe):
    found = pipe.predict_multi("اشتريت حاجة ودفعت فاتورة الكهرباء وركبت اوبر")
    assert [e["category"] for e in found] == [RIGHT, "Transportation"]
    assert [e["category"] for e in pipe.predict_multi("paid 200")] == [None]


def test_llm_cannot_rewrite_the_text(pipe):
    fake_llm(pipe, {"category": RIGHT, "corrected_text": "x" * 400})
    assert pipe.predict(UNCLEAR, use_llm=True)["corrected_text"] == UNCLEAR


def test_text_helpers():
    assert [detect_language(t) for t in ("paid taxi", "دفعت فاتورة", "دفعت Netflix", "123")] == \
        ["english", "arabic", "code-switched", "unknown"]
    assert correct_spelling("Payed electrisity bil.")[0] == "paid electricity bill."
    assert correct_spelling("paid uber") == ("paid uber", [])
    assert split_expenses("bought coffee and paid uber") == ["bought coffee", "paid uber"]
    assert split_expenses("H&M, then paid 1,000 rent") == ["H&M", "paid 1,000 rent"]
    for one in ("اشتريت وجبة", "دفعت وقود للعربية", "android phone", ",,"):
        assert split_expenses(one) == [one]


def test_spelling_of_words_outside_the_list():
    assert correct_spelling("fruits and vegatiables") == ("fruits and vegetables", ["vegatiables → vegetables"])
    assert correct_spelling("medcine, elctricity")[0] == "medicine, electricity"
    for right in ("airlines and airliners", "boots and pants", "Breadfast order", "warsha fatoura", "Talabat"):
        assert correct_spelling(right) == (right, [])


@pytest.mark.parametrize("text, categories", [
    ("i bought today some fruits and vegatiables", ["Food & Dining"]),
    ("lunch at KFC, uber home", ["Food & Dining", "Transportation"]),
    ("اشتريت خضار ودفعت فاتورة الكهرباء", ["Food & Dining", RIGHT]),
    ("dinner with mom and dad", ["Food & Dining"]),
])
def test_several_expenses(pipe, text, categories):
    assert [e["category"] for e in pipe.predict_multi(text)] == categories


def test_llm_helps_with_one_of_several_expenses(pipe):
    fake_llm(pipe, {"category": "Transportation", "corrected_text": "paid uber"})
    found = pipe.predict_multi("bought coffee and paid uber and electricity bill", use_llm=True)
    assert [e["category"] for e in found] == ["Food & Dining", "Transportation", RIGHT]


def test_qwen_checks_only_unknown_words(pipe):
    asked = []

    def qwen(message, prompt=None):
        asked.append(json.loads(message)["words"])
        return json.dumps({"fixes": {"تفااح": "تفاح", "اشتريت": "سرقت"}})

    pipe.word_checker.client, pipe.word_checker._call = object(), qwen
    for _ in range(2):  # the second time it remembers the answer
        result = pipe.predict("اشتريت تفااح من السوق", use_llm=True)
        assert (result["corrected_text"], result["spelling_source"]) == ("اشتريت تفاح من السوق", "llm")
    assert pipe.predict("Uber ride to the airport", use_llm=True)["spelling_source"] == "none"
    assert pipe.predict("اشتريت تفااح")["spelling_source"] == "none"  # LLMs not allowed
    assert asked == [["تفااح"]]


@pytest.mark.parametrize("reply", [
    "not json", "[]", '{"fixes": []}', '{"fixes": {"zzzzq": "a whole new sentence"}}', '{"fixes": {"zzzzq": "uber"}}',
    '{"fixes": {"zzzzq": 5}}', TimeoutError("slow"),
])
def test_bad_qwen_answers_change_nothing(pipe, reply):
    def qwen(message, prompt=None):
        if isinstance(reply, Exception):
            raise reply
        return reply

    pipe.word_checker.client, pipe.word_checker._call = object(), qwen
    result = pipe.predict("paid zzzzq bill", use_llm=True)
    assert (result["corrected_text"], result["spelling_source"]) == ("paid zzzzq bill", "none")


HEARD = "بعد 200 جنيه للراجل اللي صالح العربي."  # what the microphone wrote
SAID = "دفعت 200 جنيه للراجل اللي صلح العربية."


def fake_qwen(pipe, said):
    """Qwen answers with this sentence. Returns the sentences it was asked about."""
    asked = []

    def qwen(message, prompt=None):
        asked.append(message)
        if isinstance(said, Exception):
            raise said
        return json.dumps({"said": said})

    pipe.word_checker.client, pipe.word_checker._call = object(), qwen
    return asked


def test_misheard_real_words_are_repaired(pipe):
    asked = fake_qwen(pipe, SAID)
    for _ in range(2):  # the second time it remembers the answer
        result = pipe.predict(HEARD, use_llm=True, voice=True)
        assert (result["corrected_text"], result["spelling_source"]) == (SAID, "llm")
        assert result["original_text"] == HEARD
        assert result["corrections_made"] == ["بعد → دفعت", "صالح → صلح", "العربي → العربية"]
        assert result["category"] == "Transportation" and result["confidence"] >= SURE
    assert asked == [HEARD]


def test_the_whole_sentence_is_checked_for_voice_or_when_the_model_is_unsure(pipe):
    sure = "دفعت فطورة الكهرباء"
    asked = fake_qwen(pipe, "دفعت فاتورة الكهرباء")
    pipe.predict(HEARD, use_llm=True)
    pipe.predict("Uber ride to the airport", use_llm=True)
    pipe.predict(HEARD, voice=True)  # LLMs not allowed
    assert asked == [HEARD]
    assert pipe.predict(sure, use_llm=True, voice=True)["corrected_text"] == "دفعت فاتورة الكهرباء"


@pytest.mark.parametrize("text, said", [
    ("دفعت 200 لصالح السباك", "دفعت 200 جنيه للسباك"),        # other words
    ("دفعت 200 لصالح السباك", "دفعت 300 لصالح السباك"),       # another amount
    ("دفعت 200 لصالح السباك", "دفعت 200 لصالح السباك امبارح"),  # more words
    ("دفعت 200 لصالح السباك", None), ("دفعت 200 لصالح السباك", TimeoutError("slow")),
])
def test_qwen_cannot_rewrite_what_the_user_said(pipe, text, said):
    fake_qwen(pipe, said)
    result = pipe.predict(text, use_llm=True, voice=True)
    assert (result["corrected_text"], result["spelling_source"]) == (text, "none")


def test_normal_sentences_are_not_cut(pipe):
    # Some of these do hold two expenses, such as food and a taxi
    assert sum(len(pipe.predict_multi(text)) > 1 for text, _ in load_all()) <= 8


def test_simple_predict_function():
    assert predict("دفعت فاتورة الكهرباء")["category"] == RIGHT
    assert predict("paid 200")["category"] is None and "details" in predict("paid 200")["message"]


def test_api(monkeypatch):
    monkeypatch.setattr(config, "GROQ_API_KEY", None)
    with TestClient(app) as api:
        assert api.get("/api/v1/health").json()["status"] == "healthy"
        assert len(api.get("/api/v1/categories").json()["categories"]) == 10
        assert api.get("/api/v1/model").json()["accuracy_handwritten_all"] < 100

        assert api.post("/api/v1/predict", json={"text": CLEAR}).json()["data"]["category"] == RIGHT
        multi = api.post("/api/v1/predict/multi", json={"text": "اشتريت من ستاربكس وركبت أوبر"}).json()
        assert [e["category"] for e in multi["expenses"]] == ["Food & Dining", "Transportation"]
        batch = api.post("/api/v1/predict/batch", json={"transactions": [{"id": "a", "text": CLEAR}]}).json()
        assert batch["results"][0]["id"] == "a"

        unclear = api.post("/api/v1/predict", json={"text": "paid 200"})
        assert unclear.status_code == 200
        assert unclear.json()["data"]["category"] is None and unclear.json()["data"]["message"]
        assert "what you paid for" in api.post("/api/v1/predict", json={"text": " "}).json()["error"]

        assert api.post("/api/v1/predict/multi", json={"text": CLEAR, "voice": True}).json()["count"] == 1
        for bad in ("   ", "x" * 501):
            reply = api.post("/api/v1/predict", json={"text": bad})
            assert reply.status_code == 422 and reply.json()["error"]

        monkeypatch.setattr(config, "API_KEYS", ["secret"])
        assert api.post("/api/v1/predict", json={"text": CLEAR}).status_code == 401
        assert api.post("/api/v1/predict", json={"text": CLEAR}, headers={"X-API-Key": "secret"}).status_code == 200


def test_a_big_batch_does_not_use_the_llm(monkeypatch):
    monkeypatch.setattr(config, "GROQ_API_KEY", None)
    with TestClient(app) as api:
        calls = fake_llm(app.state.pipeline, {"category": RIGHT, "corrected_text": UNCLEAR})
        batch = lambda n: {"use_llm": True, "transactions": [{"text": UNCLEAR}] * n}
        assert api.post("/api/v1/predict/batch", json=batch(11)).status_code == 200
        assert calls == []
        api.post("/api/v1/predict/batch", json=batch(2))
        assert len(calls) == 2


def test_groq_calls_are_counted(monkeypatch):
    from src import usage

    class Raw:
        headers = {"x-ratelimit-remaining-requests": "97", "x-ratelimit-remaining-tokens": "7500"}

        def parse(self):
            return type("Answer", (), {"usage": type("Usage", (), {"total_tokens": 120})()})()

    class Client:
        def __init__(self, error=None):
            self.error = error
            self.chat = self.completions = self.with_raw_response = self

        def create(self, **request):
            if self.error:
                raise self.error
            return Raw()

    class RateLimitError(Exception):
        response = type("Response", (), {"headers": {"x-ratelimit-remaining-requests": "0"}})()

    usage._days.clear()
    usage.create(Client(), model="m")
    with pytest.raises(RateLimitError):
        usage.create(Client(RateLimitError()), model="m")
    (today,) = usage.report().values()
    assert today["m"] == {"calls": 2, "answered": 1, "rate_limited": 1, "failed": 0, "tokens": 120,
                          "requests_left_today": 0, "tokens_left_this_minute": 7500}

    # The daily budget: past it, Groq is not called at all
    monkeypatch.setattr(usage, "DAILY_LIMIT", 3)
    usage.create(Client(), model="m")
    with pytest.raises(usage.BudgetReached):
        usage.create(Client(RuntimeError("Groq must not be called")), model="m")
    (today,) = usage.report().values()
    assert today["m"]["calls"] == 3 and today["m"]["over_budget"] == 1
    usage.create(Client(), model="other")  # each model has its own budget
    monkeypatch.setattr(usage, "DAILY_LIMIT", 0)  # 0 means no limit
    usage.create(Client(), model="m")


def test_money_questions(monkeypatch):
    from types import SimpleNamespace

    from src import llm

    sent = {}

    def fake_create(client, **request):
        sent.update(request)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=" Yes, it fits. "))])

    monkeypatch.setattr(llm.usage, "create", fake_create)
    facts = {"spent_this_month": 1700, "budgets": [{"name": "Monthly budget", "left": 800}]}
    assert llm.MoneyAdvisor("gsk_test").ask("Can I afford 600 EGP?", facts) == "Yes, it fits."
    assert json.loads(sent["messages"][1]["content"]) == {"question": "Can I afford 600 EGP?", "facts": facts}
    assert llm.MoneyAdvisor(None).ask("Can I afford 600 EGP?", facts) is None

    def broken(client, **request):
        raise llm.usage.BudgetReached("no calls left today")

    monkeypatch.setattr(llm.usage, "create", broken)
    assert llm.MoneyAdvisor("gsk_test").ask("Can I afford 600 EGP?", facts) is None


def test_ask_api(monkeypatch):
    monkeypatch.setattr(config, "GROQ_API_KEY", None)
    with TestClient(app) as api:
        reply = api.post("/api/v1/ask", json={"question": "Can I afford 600 EGP?", "facts": {"spent_this_month": 1700}})
        assert reply.status_code == 200 and reply.json() == {"success": True, "answer": None, "status": "unavailable"}
        api.app.state.advisor.ask = lambda question, facts: "Yes."
        assert api.post("/api/v1/ask", json={"question": "x", "facts": {}}).json()["answer"] == "Yes."
        assert api.post("/api/v1/ask", json={"question": "x", "facts": {"a": "b" * 6000}}).status_code == 422
        assert api.post("/api/v1/ask", json={"question": "", "facts": {}}).status_code == 422
