from __future__ import annotations

from typing import Any
from unittest.mock import Mock, patch

import pytest

from utils.events import CreateEventsInput, Events, create_events


@patch("utils.events.insert_event", return_value={})
def test_create_events(mock_insert_event: Mock) -> None:
    input_ = CreateEventsInput(
        calendar_id="primary",
        summary="summary",
        from_date="2022-02-25",
        to_date="2022-02-27",
        start_time="09:00:00",
        end_time="09:00:00",
        weekday=False,
    )

    responses = create_events(input_)
    assert len(responses) == 2
    mock_insert_event.assert_called()


@patch("utils.events.insert_event", return_value={})
def test_create_events_with_weekday(mock_insert_event: Mock) -> None:
    input_ = CreateEventsInput(
        calendar_id="primary",
        summary="summary",
        from_date="2022-02-25",
        to_date="2022-02-27",
        start_time="09:00:00",
        end_time="09:00:00",
        weekday=True,
    )

    responses = create_events(input_)
    assert len(responses) == 1
    mock_insert_event.assert_called_once()


@pytest.mark.parametrize(
    ("from_date", "to_date", "expected_end"),
    [
        ("2026-12-15", "2026-12-16", "2026-12-16T00:00:00+0900"),
        ("2026-11-30", "2026-12-01", "2026-12-01T00:00:00+0900"),
        ("2026-12-31", "2027-01-01", "2027-01-01T00:00:00+0900"),
    ],
)
@patch("utils.events.insert_event", return_value={})
def test_create_events_ending_at_midnight(
    mock_insert_event: Mock, from_date: str, to_date: str, expected_end: str
) -> None:
    input_ = CreateEventsInput(
        calendar_id="primary",
        summary="summary",
        from_date=from_date,
        to_date=to_date,
        start_time="23:00:00",
        end_time="24:00:00",
    )

    create_events(input_)

    mock_insert_event.assert_called_once_with(
        {
            "calendarId": "primary",
            "body": {
                "summary": "summary",
                "start": {"dateTime": f"{from_date}T23:00:00+0900"},
                "end": {"dateTime": expected_end},
            },
        }
    )


EXPECTED_RESPONSE: dict[str, Any] = {
    "items": [
        {
            "status": "confirmed",
            "summary": "item 1",
            "start": {
                "dateTime": "2022-02-01T09:00:00+09:00",
                "timeZone": "Asia/Tokyo",
            },
            "end": {
                "dateTime": "2022-02-01T09:30:00+09:00",
                "timeZone": "Asia/Tokyo",
            },
        },
        {
            "status": "confirmed",
            "summary": "item 2",
            "start": {
                "dateTime": "2022-02-01T09:30:00+09:00",
                "timeZone": "Asia/Tokyo",
            },
            "end": {
                "dateTime": "2022-02-01T09:45:00+09:00",
                "timeZone": "Asia/Tokyo",
            },
        },
        {
            "status": "cancelled",
            "summary": "item cancelled",
            "start": {
                "dateTime": "2022-02-01T10:00:00+09:00",
                "timeZone": "Asia/Tokyo",
            },
            "end": {
                "dateTime": "2022-02-01T10:30:00+09:00",
                "timeZone": "Asia/Tokyo",
            },
        },
    ]
}


@patch("utils.events.fetch_events", return_value=EXPECTED_RESPONSE)
def test_events_fetch(mock_fetch_events: Mock) -> None:
    events = Events()
    params = {
        "calendarId": "primary",
        "timeMin": "2022-02-01T00:00:00+0900",
        "timeMax": "2022-02-02T00:00:00+0900",
    }
    events.fetch(params)
    assert len(events.items) == 3

    expected_item: dict[str, Any] = EXPECTED_RESPONSE["items"][0]
    item: dict = events.items[0]
    assert item["summary"] == expected_item["summary"]
