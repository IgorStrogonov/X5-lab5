"""Доменные тесты book_room с репозиториями в памяти."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room


def at(time: str) -> datetime:
    return datetime.fromisoformat(f"2027-03-16T{time}")


@pytest.mark.unit
def test_books_free_slot(room, fake_rooms, fake_bookings):
    start, end = at("10:00"), at("11:00")

    booking = book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.added == [booking]
    assert (booking.room_id, booking.organizer, booking.start_time, booking.end_time) == (
        room.id,
        "Анна",
        start,
        end,
    )


@pytest.mark.unit
def test_rejects_unknown_room(room, fake_rooms, fake_bookings):
    before = fake_bookings.added.copy()

    with pytest.raises(LookupError):
        book_room(room.id + 1, "Анна", at("10:00"), at("11:00"), fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end"),
    [
        pytest.param("10:00", "10:00", id="zero-duration"),
        pytest.param("11:00", "10:00", id="reversed"),
    ],
)
def test_rejects_invalid_interval(room, fake_rooms, fake_bookings, start, end):
    before = fake_bookings.added.copy()

    with pytest.raises(ValueError):
        book_room(room.id, "Анна", at(start), at(end), fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end", "overlaps"),
    [
        pytest.param("09:00", "10:00", False, id="touches-start"),
        pytest.param("11:00", "12:00", False, id="touches-end"),
        pytest.param("09:30", "10:30", True, id="overlaps-start"),
        pytest.param("10:30", "11:30", True, id="overlaps-end"),
        pytest.param("10:00", "11:00", True, id="same-interval"),
        pytest.param("09:00", "12:00", True, id="contains-booking"),
        pytest.param("10:15", "10:45", True, id="inside-booking"),
    ],
)
def test_booking_interval_boundaries(room, fake_rooms, fake_bookings, start, end, overlaps):
    fake_bookings.add(
        Booking(
            room_id=room.id,
            organizer="Иван",
            start_time=at("10:00"),
            end_time=at("11:00"),
        )
    )
    before = fake_bookings.added.copy()
    start_time, end_time = at(start), at(end)

    if overlaps:
        with pytest.raises(ValueError):
            book_room(room.id, "Анна", start_time, end_time, fake_rooms, fake_bookings)
        assert fake_bookings.added == before
    else:
        booking = book_room(room.id, "Анна", start_time, end_time, fake_rooms, fake_bookings)
        assert fake_bookings.added == [*before, booking]
        assert (booking.room_id, booking.start_time, booking.end_time) == (
            room.id, start_time, end_time
        )
