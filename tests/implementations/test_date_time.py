from datetime import UTC, datetime

import pytest

from serialite import (
    DateTimeSerializer,
    Errors,
    ExpectedStringError,
    Failure,
    InvalidDateTimeError,
    Success,
)

date_time_serializer = DateTimeSerializer()


def test_valid_inputs():
    data = "1969-07-20 20:17:40.000500+00:00"
    value = datetime(1969, 7, 20, 20, 17, 40, 500, tzinfo=UTC)

    assert date_time_serializer.from_data(data) == Success(value)
    assert date_time_serializer.to_data(value) == data


def test_terminal_z():
    data = "1969-07-20 20:17:40.000500Z"
    value = datetime(1969, 7, 20, 20, 17, 40, 500, tzinfo=UTC)

    assert date_time_serializer.from_data(data) == Success(value)


def test_terminal_z_without_time_is_invalid():
    data = "1969-07-20Z"
    assert date_time_serializer.from_data(data) == Failure(Errors.one(InvalidDateTimeError(data)))


def test_from_data_failure_non_string():
    data = 1969
    assert date_time_serializer.from_data(data) == Failure(Errors.one(ExpectedStringError(data)))


def test_from_data_failure_invalid_string():
    data = "Hello World"
    assert date_time_serializer.from_data(data) == Failure(Errors.one(InvalidDateTimeError(data)))


def test_to_data_failure():
    with pytest.raises(TypeError):
        _ = date_time_serializer.to_data("1969")


def test_datetime_error_to_data_and_to_string():
    e = InvalidDateTimeError("Hello World")
    assert e.to_data() == {"actual": "Hello World"}
    assert str(e) == "Expected DateTime, but got 'Hello World'"


def test_to_openapi_schema():
    schema = date_time_serializer.to_openapi_schema(lambda _: {})
    expected_schema = {"type": "string", "format": "date-time"}
    assert schema == expected_schema
