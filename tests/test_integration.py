"""Интеграционный тест записи бронирования в PostgreSQL."""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_books_room_in_postgresql(db_session):
    room = Room(name="Тестовая переговорная", capacity=4)
    db_session.add(room)
    db_session.flush()

    room_id = room.id
    start = datetime(2027, 3, 16, 10)
    end = datetime(2027, 3, 16, 11)
    booking = book_room(
        room_id, "Анна", start, end, RoomRepository(db_session), BookingRepository(db_session)
    )

    # Запрашиваем столбцы из PostgreSQL, чтобы не получить объект из кеша ORM.
    stored = db_session.execute(
        select(Booking.room_id, Booking.start_time, Booking.end_time)
        .where(Booking.id == booking.id)
    ).one()

    assert tuple(stored) == (room_id, start, end)
