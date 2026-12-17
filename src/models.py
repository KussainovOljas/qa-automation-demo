"""Схемы ответов API (pydantic v2).

Строгие типы: если сервер вернёт строку вместо числа или потеряет поле,
валидация упадёт и тест покажет, какое именно поле нарушило контракт.
"""
from pydantic import BaseModel, ConfigDict, StrictBool, StrictInt, StrictStr


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class BookingDates(_Strict):
    checkin: StrictStr
    checkout: StrictStr


class Booking(_Strict):
    firstname: StrictStr
    lastname: StrictStr
    totalprice: StrictInt
    depositpaid: StrictBool
    bookingdates: BookingDates
    additionalneeds: StrictStr | None = None


class CreateBookingResponse(_Strict):
    bookingid: StrictInt
    booking: Booking


class BookingListItem(_Strict):
    bookingid: StrictInt


class AuthResponse(_Strict):
    token: StrictStr
