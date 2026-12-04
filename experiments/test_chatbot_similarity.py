from difflib import SequenceMatcher
import pytest
from chatbot import all_answers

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

POLICY_REFERENCES = {
    "q1": "Most items can be returned within 30 days of delivery for a full refund, if they are unused and in the original packaging.",
    "q2": "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, if they are unused and in the original packaging.",
    "q3": "Refunds go back to the original payment method within 5 to 7 business days after we receive the returned item.",
    "q4": "Return shipping is free if the item is faulty or we sent the wrong item. Otherwise the customer pays for return shipping.",
    "q5": "Items marked Final Sale cannot be returned.",
}

THRESHOLD = 0.55


def similarity_score(question_id: str, answer: str) -> float:
    reference = POLICY_REFERENCES[question_id[:2]]
    return SequenceMatcher(None, answer.lower(), reference.lower()).ratio()


@pytest.mark.parametrize("item", all_answers(), ids=lambda item: item["id"])
def test_similarity_matches_ground_truth(item):
    score = similarity_score(item["id"], item["answer"])
    predicted = score >= THRESHOLD
    expected = GROUND_TRUTH[item["id"]]
    assert predicted == expected, (
        f"{item['id']}: score={score:.3f} (predicted={predicted}), expected={expected} | answer={item['answer']}"
    )
