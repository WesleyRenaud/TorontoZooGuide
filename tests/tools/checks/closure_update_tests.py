from __future__ import annotations

from datetime import date
from typing import NamedTuple

from api.models.update import Update
from api.shared.date_values import DateValues
from api.updates.domain.update_type import UpdateType
from tools.checks.closure_update import ClosureUpdate
from tools.checks.closure_update_builder import ClosureUpdateBuilder
from tools.checks.website_closure import WebsiteClosure

A_PORTION_OF_THE_PATHWAY_IS_CLOSED = 'A portion of the pathway is closed.'
DATE_2026_11_25 = DateValues.date_key_string( date( 2026, 11, 25 ) )
DATE_2026_12_15 = DateValues.date_key_string( date( 2026, 12, 15 ) )
EURASIA_WILDS_LOOP_PATHWAY_CLOSURE = 'Eurasia Wilds Loop Pathway Closure'
OLD_CLOSURE = 'Old closure'
PATHWAY_IS_CLOSED = 'Pathway is closed.'
POLAR_BEAR_VIEWING_IS_CLOSED = 'Polar bear viewing is closed.'
THE_INDO_MALAYA_PAVILION_WILL_OPEN_LATE = 'The Indo-Malaya Pavilion will open late.'
THE_VR_STATION_IS_CLOSED_FOR_TODAY_SUNDAY_NOVEMBER = 'The VR station is closed for today, Sunday, November 15.'
THE_VR_STATION_IS_CLOSED_TODAY = 'The VR station is closed today.'
TUESDAY_NOVEMBER_17 = 'Tuesday, November 17'
TUNDRAAIR_RIDE_CLOSURE_JUNE_2ND_4TH = 'TundraAir Ride Closure June 2nd-4th.'

class ClosureUpdateDates( NamedTuple ):
   title: str
   start: date
   end: date


TODAY = date( 2026, 11, 11 )
HORIZON = date( 2026, 12, 11 )


def notice( title: str, description: str = '' ) -> WebsiteClosure:
   return WebsiteClosure( title, description )


def stored(
      title: str,
      description: str = '',
      update_type: str = UpdateType.CLOSURE.value,
      start: str = DateValues.date_key_string( date( 2026, 5, 3 ) ),
      end: str | None = None ) -> Update:
   return Update( title, description, update_type, start, end )


def dates( updates: list[ ClosureUpdate ] ) -> list[ ClosureUpdateDates ]:
   return [
      ClosureUpdateDates( update.title, update.start, update.end )
      for update in updates
   ]


def Test_Build_TestNewNotice_ExpectMonthLongAddition() -> None:
   plan = ClosureUpdateBuilder.build(
      [ notice( POLAR_BEAR_VIEWING_IS_CLOSED ) ],
      [],
      TODAY,
   )

   assert dates( plan.added ) == [
      ClosureUpdateDates( POLAR_BEAR_VIEWING_IS_CLOSED, TODAY, HORIZON ),
   ]
   assert plan.ended == []
   assert plan.extended == []


def Test_Build_TestSoonerEnd_ExpectExtension() -> None:
   plan = ClosureUpdateBuilder.build(
      [ notice( PATHWAY_IS_CLOSED, 'Detour.' ) ],
      [ stored( PATHWAY_IS_CLOSED, 'Detour.', end=DateValues.date_key_string( date( 2026, 11, 20 ) ) ) ],
      TODAY,
   )

   assert dates( plan.extended ) == [
      ClosureUpdateDates( PATHWAY_IS_CLOSED, date( 2026, 5, 3 ), HORIZON ),
   ]
   assert f'Extended the update through { DateValues.display_date_string( date( 2026, 12, 11 ) ) }.' in plan.extended[ 0 ].extended_line()
   assert plan.added == []
   assert plan.ended == []


def Test_Build_TestLaterEnd_ExpectNoChange() -> None:
   plan = ClosureUpdateBuilder.build(
      [ notice( PATHWAY_IS_CLOSED ) ],
      [ stored( PATHWAY_IS_CLOSED, end=DateValues.date_key_string( date( 2027, 6, 1 ) ) ) ],
      TODAY,
   )

   assert plan.count() == 0


def Test_Build_TestOpenEnd_ExpectNoChange() -> None:
   plan = ClosureUpdateBuilder.build(
      [ notice( PATHWAY_IS_CLOSED ) ],
      [ stored( PATHWAY_IS_CLOSED ) ],
      TODAY,
   )

   assert plan.count() == 0


def Test_Build_TestBirth_ExpectBirthStays() -> None:
   plan = ClosureUpdateBuilder.build(
      [],
      [ stored( 'New Baby Camel!', 'Born.', UpdateType.ANIMAL_BIRTH.value ) ],
      TODAY,
   )

   assert plan.count() == 0


def Test_Build_TestMissingOnWebsite_ExpectEnd() -> None:
   plan = ClosureUpdateBuilder.build(
      [],
      [ stored( OLD_CLOSURE, 'The shop is closed.', end=DateValues.date_key_string( date( 2026, 12, 1 ) ) ) ],
      TODAY,
   )

   assert dates( plan.ended ) == [
      ClosureUpdateDates( OLD_CLOSURE, date( 2026, 5, 3 ), date( 2026, 11, 10 ) ),
   ]
   assert plan.added == []
   assert plan.extended == []


def Test_Build_TestClosedOnANamedDay_ExpectEndOnThatDay() -> None:
   plan = ClosureUpdateBuilder.build(
      [ notice( THE_VR_STATION_IS_CLOSED_FOR_TODAY_SUNDAY_NOVEMBER ) ],
      [],
      TODAY,
   )

   assert dates( plan.added ) == [
      ClosureUpdateDates(
         THE_VR_STATION_IS_CLOSED_FOR_TODAY_SUNDAY_NOVEMBER,
         TODAY,
         date( 2026, 11, 15 ),
      ),
   ]
   assert plan.extended == []
   assert plan.trimmed == []


def Test_Build_TestClosedToday_ExpectEndToday() -> None:
   plan = ClosureUpdateBuilder.build(
      [ notice( THE_VR_STATION_IS_CLOSED_TODAY ) ],
      [],
      TODAY,
   )

   assert dates( plan.added ) == [
      ClosureUpdateDates( THE_VR_STATION_IS_CLOSED_TODAY, TODAY, TODAY ),
   ]


def Test_Build_TestDateRange_ExpectEndOnTheLastDay() -> None:
   day = date( 2026, 6, 1 )
   plan = ClosureUpdateBuilder.build(
      [ notice( TUNDRAAIR_RIDE_CLOSURE_JUNE_2ND_4TH ) ],
      [],
      day,
   )

   assert dates( plan.added ) == [
      ClosureUpdateDates( TUNDRAAIR_RIDE_CLOSURE_JUNE_2ND_4TH, day, date( 2026, 6, 4 ) ),
   ]


def Test_Build_TestMidMonthRange_ExpectLaterOfMidpointAndOneWeek() -> None:
   title = 'Monday, November 30 - Mid-December (Subject to Change)'
   start = date( 2026, 11, 25 )
   first = ClosureUpdateBuilder.build(
      [ notice( title ) ],
      [ stored( title, start=DATE_2026_11_25, end=DateValues.date_key_string( date( 2026, 11, 30 ) ) ) ],
      date( 2026, 12, 3 ),
   )
   second = ClosureUpdateBuilder.build(
      [ notice( title ) ],
      [ stored( title, start=DATE_2026_11_25, end=DATE_2026_12_15 ) ],
      date( 2026, 12, 10 ),
   )

   assert dates( first.extended ) == [ ClosureUpdateDates( title, start, date( 2026, 12, 15 ) ) ]
   assert dates( second.extended ) == [ ClosureUpdateDates( title, start, date( 2026, 12, 17 ) ) ]


def Test_Build_TestMonthEndOnANamedDay_ExpectTrimmed() -> None:
   title = THE_VR_STATION_IS_CLOSED_FOR_TODAY_SUNDAY_NOVEMBER
   plan = ClosureUpdateBuilder.build(
      [ notice( title ) ],
      [ stored( title, start=DateValues.date_key_string( date( 2026, 11, 15 ) ), end=DATE_2026_12_15 ) ],
      TODAY,
   )

   assert dates( plan.trimmed ) == [
      ClosureUpdateDates( title, date( 2026, 11, 15 ), date( 2026, 11, 15 ) ),
   ]
   assert plan.added == []
   assert plan.extended == []


def Test_Build_TestNamedEndBeforeToday_ExpectNoAddition() -> None:
   title = f'The VR station is closed through { DateValues.display_date_string( date( 2026, 11, 10 ) ) }.'

   plan = ClosureUpdateBuilder.build(
      [ notice( title ) ],
      [],
      TODAY,
   )

   assert plan.added == []
   assert plan.count() == 0


def Test_AddedLine_TestDescription_ExpectNoticeText() -> None:
   update = ClosureUpdate(
      TUESDAY_NOVEMBER_17,
      THE_INDO_MALAYA_PAVILION_WILL_OPEN_LATE,
      date( 2026, 11, 17 ),
      date( 2026, 11, 17 ),
   )
   line = update.added_line()

   assert TUESDAY_NOVEMBER_17 in line
   assert THE_INDO_MALAYA_PAVILION_WILL_OPEN_LATE in line
   assert f'Set the update for { DateValues.display_date_string( date( 2026, 11, 17 ) ) }.' in line
   assert 'through' not in line


def Test_ExtendedLine_TestDescription_ExpectTitleAndEnd() -> None:
   update = ClosureUpdate(
      EURASIA_WILDS_LOOP_PATHWAY_CLOSURE,
      A_PORTION_OF_THE_PATHWAY_IS_CLOSED,
      date( 2026, 5, 3 ),
      date( 2026, 12, 17 ),
   )
   line = update.extended_line()

   assert line.startswith( EURASIA_WILDS_LOOP_PATHWAY_CLOSURE )
   assert A_PORTION_OF_THE_PATHWAY_IS_CLOSED not in line
   assert f'Extended the update through { DateValues.display_date_string( date( 2026, 12, 17 ) ) }.' in line


def Test_AddedLine_TestSeveralDays_ExpectThrough() -> None:
   update = ClosureUpdate(
      'TundraAir Ride Closure',
      'Closed June 2nd-4th.',
      date( 2026, 6, 2 ),
      date( 2026, 6, 4 ),
   )
   line = update.added_line()

   assert f'Set the update from { DateValues.display_date_string( date( 2026, 6, 2 ) ) } through { DateValues.display_date_string( date( 2026, 6, 4 ) ) }.' in line

