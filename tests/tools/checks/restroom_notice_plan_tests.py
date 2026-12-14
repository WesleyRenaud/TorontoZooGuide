from __future__ import annotations

from datetime import date

from api.restrooms.data_access.restroom_record import RestroomRecord
from api.shared.date_values import DateValues
from tools.checks.restroom_notice import RestroomNotice
from tools.checks.restroom_notice_plan import RestroomNoticePlan

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_12_01 = DateValues.date_key_string( date( 2026, 12, 1 ) )
EURASIA_RESTROOM = 'Eurasia Restroom'
NEW_WORDING = 'New wording.'
OLD_WORDING = 'Old wording.'
THE_EURASIA_WASHROOMS_ARE_CLOSED = 'The Eurasia washrooms are closed.'

TODAY = date( 2026, 11, 14 )


def record(
      title: str,
      is_closed: int | None = None,
      message: str | None = None,
      start: str | None = None,
      end: str | None = None,
      alert: str | None = None,
      alert_start: str | None = None,
      alert_end: str | None = None ) -> RestroomRecord:
   return RestroomRecord(
      title,
      0,
      0,
      is_closed,
      message,
      start,
      end,
      alert,
      alert_start,
      alert_end,
   )


def Test_Build_TestNewNotice_ExpectMonthLongClosure() -> None:
   plan = RestroomNoticePlan.build(
      [ RestroomNotice( EURASIA_RESTROOM, THE_EURASIA_WASHROOMS_ARE_CLOSED, True ) ],
      [],
      TODAY,
   )

   assert [ ( change.restroom, change.start, change.end ) for change in plan.added ] == [
      ( EURASIA_RESTROOM, TODAY, date( 2026, 12, 14 ) ),
   ]
   assert plan.ended == []
   assert plan.extended == []


def Test_Build_TestMissingNotice_ExpectEndedToday() -> None:
   plan = RestroomNoticePlan.build(
      [],
      [ record( EURASIA_RESTROOM, 1, THE_EURASIA_WASHROOMS_ARE_CLOSED, DATE_2026_11_01, DATE_2026_12_01 ) ],
      TODAY,
   )

   assert [ ( change.restroom, change.start, change.end, change.closure ) for change in plan.ended ] == [
      ( EURASIA_RESTROOM, date( 2026, 11, 1 ), TODAY, True ),
   ]
   assert plan.added == []


def Test_Build_TestSameWording_ExpectExtendedToTheMonth() -> None:
   message = THE_EURASIA_WASHROOMS_ARE_CLOSED
   plan = RestroomNoticePlan.build(
      [ RestroomNotice( EURASIA_RESTROOM, message, True ) ],
      [ record( EURASIA_RESTROOM, 1, message, DATE_2026_11_01, DateValues.date_key_string( date( 2026, 11, 20 ) ) ) ],
      TODAY,
   )

   assert [ ( change.start, change.end ) for change in plan.extended ] == [
      ( date( 2026, 11, 1 ), date( 2026, 12, 14 ) ),
   ]
   assert plan.added == []
   assert plan.ended == []


def Test_Build_TestLongerEnd_ExpectLeftAlone() -> None:
   message = THE_EURASIA_WASHROOMS_ARE_CLOSED
   plan = RestroomNoticePlan.build(
      [ RestroomNotice( EURASIA_RESTROOM, message, True ) ],
      [ record( EURASIA_RESTROOM, 1, message, DateValues.date_key_string( date( 2026, 5, 1 ) ), DateValues.date_key_string( date( 2027, 6, 1 ) ) ) ],
      TODAY,
   )

   assert plan.count() == 0


def Test_Build_TestDifferentWording_ExpectReplacement() -> None:
   plan = RestroomNoticePlan.build(
      [ RestroomNotice( EURASIA_RESTROOM, NEW_WORDING, True ) ],
      [ record( EURASIA_RESTROOM, 1, OLD_WORDING, DATE_2026_11_01, DATE_2026_12_01 ) ],
      TODAY,
   )

   assert [ change.message for change in plan.added ] == [ NEW_WORDING ]
   assert [ change.message for change in plan.ended ] == [ OLD_WORDING ]
   assert plan.extended == []


def Test_Build_TestOpenRowAndPastAlert_ExpectIgnored() -> None:
   plan = RestroomNoticePlan.build(
      [],
      [
         record( 'Entrance Restroom', 0, None, DateValues.date_key_string( date( 2026, 4, 26 ) ), None ),
         record(
            'Zootique Restroom',
            alert='The washroom will open late.',
            alert_start=DATE_2026_06_01,
            alert_end=DATE_2026_06_01,
         ),
      ],
      TODAY,
   )

   assert plan.count() == 0
