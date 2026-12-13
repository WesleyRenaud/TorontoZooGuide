from __future__ import annotations

from datetime import date

from api.shared.date_span import DateSpan


def Test_IsNextDay_TestOpenEndedSpan_ExpectFalse() -> None:
   span = DateSpan( start=date( 2026, 6, 1 ), end=None )
   day = date( 2026, 6, 2 )

   is_next = span.is_next_day( day )

   assert is_next is False


def Test_IsNextDay_TestDayAfterEnd_ExpectTrue() -> None:
   span = DateSpan( start=date( 2026, 6, 1 ), end=date( 2026, 6, 1 ) )
   day = date( 2026, 6, 2 )

   is_next = span.is_next_day( day )

   assert is_next is True


def Test_IsNextDay_TestLaterDay_ExpectFalse() -> None:
   span = DateSpan( start=date( 2026, 6, 1 ), end=date( 2026, 6, 1 ) )
   day = date( 2026, 6, 3 )

   is_next = span.is_next_day( day )

   assert is_next is False
