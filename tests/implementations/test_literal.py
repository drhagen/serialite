import pytest

from serialite import Errors, Failure, LiteralSerializer, Success, UnknownValueError

literal_serializer = LiteralSerializer("none", 1, 2, 3)


@pytest.mark.parametrize("data", ["none", 2])
def test_valid_inputs(data):
    assert literal_serializer.from_data(data) == Success(data)
    assert literal_serializer.to_data(data) == data


def test_invalid_input():
    data = "invalid"

    assert literal_serializer.from_data(data) == Failure(
        Errors.one(UnknownValueError(["none", 1, 2, 3], "invalid"))
    )
    with pytest.raises(ValueError):
        _ = literal_serializer.to_data(data)


@pytest.mark.parametrize(
    ("literal", "data"),
    [(1, True), (0, False), (True, 1), (False, 0), (1.0, True), (False, 0.0)],
)
def test_booleans_and_numbers_are_distinct(literal, data):
    serializer = LiteralSerializer(literal)
    assert serializer.from_data(data) == Failure(Errors.one(UnknownValueError([literal], data)))
    with pytest.raises(ValueError):
        serializer.to_data(data)


@pytest.mark.parametrize("data", [True, 1])
def test_mixed_literals_preserve_input_type(data):
    serializer = LiteralSerializer(1, True)
    assert serializer.from_data(data).unwrap() is data
    assert serializer.to_data(data) is data


def test_unknown_value_error_to_data_and_to_string():
    e = UnknownValueError(["none", 1, 2, 3], "invalid")
    assert e.to_data() == {"actual": "invalid", "possibilities": ["none", 1, 2, 3]}
    assert str(e) == "Expected one of ['none', 1, 2, 3], but got 'invalid'"


def test_to_openapi_schema():
    schema = literal_serializer.to_openapi_schema(lambda _: {})
    expected_schema = {"enum": ["none", 1, 2, 3]}
    assert schema == expected_schema


def test_to_openapi_schema_string():
    string_literal = LiteralSerializer("foo", "bar", "baz")
    schema = string_literal.to_openapi_schema(lambda _: {})
    expected_schema = {"type": "string", "enum": ["foo", "bar", "baz"]}
    assert schema == expected_schema


def test_to_openapi_schema_integer():
    integer_literal = LiteralSerializer(1, 2, 3)
    schema = integer_literal.to_openapi_schema(lambda _: {})
    expected_schema = {"type": "integer", "enum": [1, 2, 3]}
    assert schema == expected_schema


def test_to_openapi_schema_number():
    number_literal = LiteralSerializer(1.5, 2.5, 3.5)
    schema = number_literal.to_openapi_schema(lambda _: {})
    expected_schema = {"type": "number", "enum": [1.5, 2.5, 3.5]}
    assert schema == expected_schema
