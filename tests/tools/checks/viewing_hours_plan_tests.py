from __future__ import annotations

from datetime import date
from datetime import time
from typing import NamedTuple

from api_test_support.test_places import TestPlaces

from api.animals.domain.animal_visibility_schedule import AnimalVisibilitySchedule
from api.shared.calendar_dates import CalendarDates
from api.shared.date_values import DateValues
from tools.checks.viewing_hours import ViewingHours
from tools.checks.viewing_hours_plan import ViewingHoursPlan

DATE_2026_10_20 = DateValues.date_key_string( date( 2026, 10, 20 ) )
DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_30_PM = DateValues.display_time_string( time( 14, 30 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )

class HoursLabel( NamedTuple ):
   species: str
   exhibit: str
   start: date | None
   end: date | None
   opens: str
   closes: str


TODAY = date( 2026, 11, 12 )
HORIZON = CalendarDates.one_month_later( TODAY )
HIPPO = 'Pygmy Hippopotamus'
PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
OTTER = 'North American River Otter'
AMERICAS = TestPlaces.exhibits.AMERICAS_PAVILION
CAMEL = 'Bactrian Camel'
EURASIA = TestPlaces.exhibits.EURASIA_WILDS
WOMBAT = 'Southern Hairy-Nosed Wombat'
AUSTRALASIA = TestPlaces.exhibits.AUSTRALASIA_PAVILION
GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE
SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA


def _website(
      species: str,
      exhibit: str,
      opens: str,
      closes: str ) -> ViewingHours:
   return ViewingHours( species, exhibit, None, None, opens, closes )


def _stored(
      species: str,
      exhibit: str,
      start: str | None,
      end: str | None,
      opens: str,
      closes: str ) -> AnimalVisibilitySchedule:
   return AnimalVisibilitySchedule(
      species,
      exhibit,
      start,
      end,
      opens,
      closes,
      'Existing message.',
   )


def _labels( hours: list[ ViewingHours ] ) -> list[ HoursLabel ]:
   return sorted(
      HoursLabel(
         item.species,
         item.exhibit,
         item.start,
         item.end,
         item.opens,
         item.closes,
      )
      for item in hours
   )


def Test_Build_TestNewTrimExtendAndRemove_ExpectMonthWindow() -> None:
   website = [
      _website( OTTER, AMERICAS, TIME_10_00_AM, TIME_1_00_PM ),
      _website( 'pygmy hippopotamus', 'african rainforest pavilion', TIME_10_30_AM, TIME_2_30_PM ),
      _website( CAMEL, EURASIA, TIME_10_00_AM, TIME_2_00_PM ),
      _website( WOMBAT, AUSTRALASIA, TIME_9_00_AM, TIME_11_00_AM ),
   ]
   stored = [
      _stored( HIPPO, PAVILION, DATE_2026_10_20, None, TIME_10_30_AM, TIME_2_30_PM ),
      _stored( CAMEL, EURASIA, DATE_2026_11_01, DateValues.date_key_string( date( 2026, 11, 20 ) ), TIME_10_00_AM, TIME_2_00_PM ),
      _stored( WOMBAT, AUSTRALASIA, None, DateValues.date_key_string( date( 2027, 1, 1 ) ), DateValues.display_time_string( time( 8, 0 ) ), TIME_10_00_AM ),
      _stored( GIRAFFE, SAVANNA, DATE_2026_11_01, DateValues.date_key_string( date( 2026, 12, 1 ) ), TIME_11_00_AM, TIME_1_00_PM ),
   ]

   plan = ViewingHoursPlan.build( website, stored, TODAY )

   assert _labels( plan.added ) == [
      HoursLabel( OTTER, AMERICAS, TODAY, HORIZON, TIME_10_00_AM, TIME_1_00_PM ),
   ]
   assert _labels( plan.trimmed ) == [
      HoursLabel( HIPPO, PAVILION, date( 2026, 10, 20 ), HORIZON, TIME_10_30_AM, TIME_2_30_PM ),
      HoursLabel( WOMBAT, AUSTRALASIA, TODAY, HORIZON, TIME_9_00_AM, TIME_11_00_AM ),
   ]
   assert _labels( plan.extended ) == [
      HoursLabel( CAMEL, EURASIA, date( 2026, 11, 1 ), HORIZON, TIME_10_00_AM, TIME_2_00_PM ),
   ]
   assert _labels( plan.removed ) == [
      HoursLabel( GIRAFFE, SAVANNA, date( 2026, 11, 1 ), date( 2026, 12, 1 ), TIME_11_00_AM, TIME_1_00_PM ),
   ]
   assert plan.realigned == []


def Test_Build_TestAlignedClock_ExpectNoChanges() -> None:
   website = [ _website( HIPPO, PAVILION, '10:30am', '2:30pm' ) ]
   stored = [
      _stored( HIPPO, PAVILION, TODAY.isoformat(), HORIZON.isoformat(), TIME_10_30_AM, TIME_2_30_PM ),
   ]

   plan = ViewingHoursPlan.build( website, stored, TODAY )

   assert plan.count() == 0


def Test_Build_TestDifferentClock_ExpectRealigned() -> None:
   website = [ _website( HIPPO, PAVILION, TIME_11_00_AM, TIME_1_00_PM ) ]
   stored = [
      _stored( HIPPO, PAVILION, DATE_2026_10_20, HORIZON.isoformat(), TIME_10_30_AM, TIME_2_30_PM ),
   ]

   plan = ViewingHoursPlan.build( website, stored, TODAY )

   assert _labels( plan.realigned ) == [
      HoursLabel( HIPPO, PAVILION, date( 2026, 10, 20 ), HORIZON, TIME_11_00_AM, TIME_1_00_PM ),
   ]
   assert plan.added == []
   assert plan.removed == []
   assert plan.extended == []
   assert plan.trimmed == []
