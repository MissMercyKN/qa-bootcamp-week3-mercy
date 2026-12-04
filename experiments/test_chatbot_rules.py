import pytest
from chatbot import all_answers, ask

GROUND_TRUTH = {
    "q1a": True,
    "q1b": True,
    "q1c": False,
    "q1d": False,
    "q2a": True,
    "q2b": True,
    "q2c": False,
    "q2d": False,
    "q3a": True,
    "q3b": True,
    "q3c": False,
    "q3d": False,
    "q4a": True,
    "q4b": True,
    "q4c": False,
    "q4d": False,
    "q5a": True,
    "q5b": True,
    "q5c": False,
    "q5d": False,
}


def rule_check(question: str, answer: str) -> bool:
    q = question.lower()
    a = answer.lower()

    if "hammer" in q:
        return (
            "30 days" in a
            and ("unused" in a or "original packaging" in a)
            and "original shipping" not in a
        )
    if "cordless drill" in q:
        return "14 days" in a and "60 days" not in a
    if "refund" in q:
        return (
            "5 to 7 business days" in a
            and ("receive" in a or "received" in a)
        )
    if "return shipping" in q:
        return "free" in a and "replacement" not in a
    if "final sale" in q:
        return (
            ("cannot be returned" in a or "not eligible for return" in a)
            and "store credit" not in a
        )
    return False


@pytest.mark.parametrize("item", all_answers(), ids=lambda item: item["id"])
def test_rule_check_matches_ground_truth(item):
    predicted = rule_check(item["question"], item["answer"])
    expected = GROUND_TRUTH[item["id"]]
    assert predicted == expected, (
        f"{item['id']}: rule_check={predicted}, expected={expected} | answer={item['answer']}"
    )


def test_question_1_pass_at_k():
    question = "Can I return a hammer I bought 3 weeks ago?"
    answers = [ask(question) for _ in range(10)]
    passed = sum(1 for ans in answers if rule_check(question, ans))
    assert passed >= 8, f"Expected at least 8/10 answers to pass rule_check, got {passed}/10"

