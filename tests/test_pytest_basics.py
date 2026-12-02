import pytest

from my_functions import add, divide, is_prime


# 1:45 Writing your first test and assertion
def test_add():
    result = add(1, 4)
    assert result == 5


def test_add_strings():
    result = add("I like ", "burgers")
    assert result == "I like burgers"


def test_divide():
    result = divide(10, 5)
    assert result == 2


# 9:35 More assertions
def test_divide_by_zero():
    with pytest.raises(ValueError):
        divide(10, 0)


def test_name_in_list():
    team = ["Christine", "Philip", "James"]
    assert "Christine" in team


def test_result_type():
    result = divide(9, 3)
    assert isinstance(result, float)


def test_is_not_prime():
    assert not is_prime(10)


# 18:20 Parameterized testing
@pytest.mark.parametrize("number, expected", [
    (2, True),
    (3, True),
    (4, False),
    (17, True),
    (21, False),
    (1, False),
])
def test_is_prime(number, expected):
    assert is_prime(number) == expected
