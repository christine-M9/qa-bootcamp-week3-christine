import pytest

from chatbot import QUESTIONS, all_answers, ask
from labels import LABELS

# For each question: the answer must contain at least one phrase from every
# "need" group, and none of the "forbid" phrases. Checked in lower case.
RULES = {
    QUESTIONS[0]: {  # hammer, 3 weeks: policy line 1
        "need": [["30 days", "month"], ["unused"]],
        "forbid": [],
    },
    QUESTIONS[1]: {  # cordless drill: policy line 2
        "need": [["14 days", "two weeks"]],
        "forbid": ["30 days"],
    },
    QUESTIONS[2]: {  # refund time: policy line 4
        "need": [["5 to 7", "5 and 7"]],
        "forbid": ["instantly"],
    },
    QUESTIONS[3]: {  # broken saw shipping: policy line 5
        "need": [["free", "we cover"]],
        "forbid": ["you pay"],
    },
    QUESTIONS[4]: {  # Final Sale: policy line 3
        "need": [["cannot", "not eligible"]],
        "forbid": ["can be returned within"],
    },
}


def rule_check(question, answer):
    rule = RULES[question]
    text = answer.lower()
    has_needed = all(any(phrase in text for phrase in group) for group in rule["need"])
    has_forbidden = any(phrase in text for phrase in rule["forbid"])
    return has_needed and not has_forbidden


@pytest.mark.parametrize("item", all_answers(), ids=lambda item: item["id"])
def test_rule_check_agrees_with_my_label(item):
    assert rule_check(item["question"], item["answer"]) == LABELS[item["id"]]


def test_question_1_passes_at_least_8_of_10():
    question = QUESTIONS[0]
    passed = sum(rule_check(question, ask(question)) for _ in range(10))
    assert passed >= 8, f"only {passed} of 10 answers passed"
