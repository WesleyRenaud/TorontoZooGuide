from __future__ import annotations

import calendar
from collections.abc import Callable
from datetime import date
from datetime import datetime
from datetime import time
from datetime import timezone
from datetime import tzinfo

from api_test_support.frozen_datetime import patch_database_today
import pytest

from api.app_string_provider import AppStringProvider
from api.shared.calendar_dates import DateValues
from api.types import Types

DATE_2026_06_14 = DateValues.date_key_string( date( 2026, 6, 14 ) )
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
JUNE_15_2026 = 'June 15, 2026'
LEFT_RIGHT_EXPECTED = 'left, right, expected'
TEXT_1_45_30_PM = '1:45:30 PM'
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_10_00_AM = '10:00 AM'
TIME_10_15_AM = '10:15 AM'
TIME_10_30_AM = '10:30 AM'
TIME_13_45 = DateValues.time_key_string( time( 13, 45 ) )
TIME_1_00_PM = '1:00 PM'
TIME_1_45_PM = '1:45 PM'
TIME_2_00_PM = '2:00 PM'
TIME_3_30_PM = '3:30 PM'
VALUE_EXPECTED = 'value, expected'

MISSING_START_FALLBACK_DATE = date( 2026, 6, 15 )


class _Clock( datetime ):
   instant = datetime( 2026, 11, 8, 0, 30, tzinfo=timezone.utc )


   @classmethod
   def now( cls, tz: tzinfo | None = None ) -> datetime:
      if tz == None:
         return cls.instant.replace( tzinfo=None )

      return cls.instant.astimezone( tz )


@pytest.fixture
def freeze_database_today( monkeypatch: pytest.MonkeyPatch ) -> Callable[ [ date ], None ]:
   def freeze( value: date ) -> None:
      patch_database_today( monkeypatch, value )

   return freeze


@pytest.mark.parametrize(
   VALUE_EXPECTED,
   [
      ( None, None ),
      ( date( 2026, 6, 15 ), date( 2026, 6, 15 ) ),
      ( datetime( 2026, 6, 15, 9, 30 ), date( 2026, 6, 15 ) ),
      ( DATE_2026_06_15, date( 2026, 6, 15 ) ),
      ( f'{ DateValues.date_key_string( date( 2026, 6, 15 ) ) } { DateValues.time_key_string( time( 9, 30 ) ) }', date( 2026, 6, 15 ) )
   ]
)
def Test_ParseDateValue( value: Types.DateInput, expected: date | None ) -> None:
   parsed = DateValues.parse_date_value( value )

   assert parsed == expected


@pytest.mark.parametrize(
   VALUE_EXPECTED,
   [
      ( None, None ),
      ( '', None ),
      ( '  ', None ),
      ( DATE_2026_06_15, DATE_2026_06_15 ),
      ( date( 2026, 6, 15 ), DATE_2026_06_15 ),
      ( datetime( 2026, 6, 15, 9, 30 ), DATE_2026_06_15 ),
   ]
)
def Test_normalize_date_key( value: Types.DateInput, expected: Types.DateKey | None ) -> None:
   date_key = DateValues.normalize_date_key( value )

   assert date_key == expected


def Test_NormalizeDateKey_TestUnsupportedDateStrings_ExpectNone() -> None:
   value = JUNE_15_2026

   date_key = DateValues.normalize_date_key( value )

   assert date_key is None


def Test_ResolveOpenEndedDateRange_TestOpenEndDate_ExpectPreserved() -> None:
   start_date = DateValues.date_key_string( date( 2026, 6, 1 ) )
   end_date = None

   date_range = DateValues.resolve_open_ended_date_range(
      start_date=start_date,
      end_date=end_date )

   assert date_range.start_date == start_date
   assert date_range.end_date is None


def Test_ResolveOpenEndedDateRange_TestMissingStart_ExpectUsesFrozenToday(
      freeze_database_today: Callable[ [ date ], None ] ) -> None:
   freeze_database_today( MISSING_START_FALLBACK_DATE )

   date_range = DateValues.resolve_open_ended_date_range(
      start_date=None,
      end_date=None )

   assert date_range.start_date == MISSING_START_FALLBACK_DATE.isoformat()
   assert date_range.end_date is None


def Test_ParseDateValue_TestUnsupportedFormat_ExpectValueError() -> None:
   value = JUNE_15_2026

   with pytest.raises( ValueError ):
      DateValues.parse_date_value( value )


@pytest.mark.parametrize(
   VALUE_EXPECTED,
   [
      ( None, None ),
      ( '', None ),
      ( '   ', None ),
      ( TIME_1_00_PM, TIME_1_00_PM ),
      ( '1:00pm', TIME_1_00_PM ),
      ( '1:00PM', TIME_1_00_PM ),
      ( TIME_13_45, TIME_1_45_PM ),
      ( DateValues.time_key_string( time( 13, 45, 30 ) ), TEXT_1_45_30_PM ),
      ( TIME_10_00, TIME_10_00_AM ),
      ( 'not-a-time', None ),
   ]
)
def Test_normalize_schedule_time(
      value: str | None,
      expected: str | None ) -> None:
   normalized = DateValues.normalize_schedule_time( value )

   assert normalized == expected


@pytest.mark.parametrize(
   VALUE_EXPECTED,
   [
      ( None, None ),
      ( '', None ),
      ( '   ', None ),
      ( TIME_1_00_PM, TIME_1_00_PM ),
      ( '1:00pm', TIME_1_00_PM ),
      ( '1:00PM', TIME_1_00_PM ),
      ( TIME_13_45, TIME_1_45_PM ),
      ( DateValues.time_key_string( time( 13, 45, 30 ) ), TEXT_1_45_30_PM ),
      ( TIME_10_00, TIME_10_00_AM ),
      ( 'not-a-time', None ),
   ]
)
def Test_normalize_itinerary_schedule_time(
      value: str | None,
      expected: str | None ) -> None:
   normalized = DateValues.normalize_itinerary_schedule_time( value )

   assert normalized == expected


@pytest.mark.parametrize(
   'values, expected',
   [
      ( [], [] ),
      ( [ TIME_2_00_PM, TIME_3_30_PM ], [ TIME_2_00_PM, TIME_3_30_PM ] ),
      ( [ TIME_3_30_PM, DateValues.time_key_string( time( 15, 30 ) ), TIME_2_00_PM ], [ TIME_3_30_PM, TIME_2_00_PM ] ),
      ( [ TIME_1_00_PM, 'not-a-time', DateValues.time_key_string( time( 13, 0 ) ) ], [ TIME_1_00_PM ] ),
   ]
)
def Test_normalize_unique_schedule_times(
      values: list[ str ],
      expected: list[ str ] ) -> None:
   unique_times = DateValues.normalize_unique_schedule_times( values )

   assert unique_times == expected


@pytest.mark.parametrize(
   VALUE_EXPECTED,
   [
      ( None, '' ),
      ( '', '' ),
      ( '   ', '' ),
      ( TIME_09_30, TIME_09_30 ),
      ( ' 1:00 PM ', TIME_1_00_PM ),
   ]
)
def Test_normalize_schedule_time_key(
      value: str | None,
      expected: str ) -> None:
   time_key = DateValues.normalize_schedule_time_key( value )

   assert time_key == expected


def Test_TimeKeyString_TestHoursAndMinutes_ExpectKey() -> None:
   key = DateValues.time_key_string( time( 9, 30 ) )

   assert key == '09:30'


def Test_TimeKeyString_TestWithSeconds_ExpectSecondsKept() -> None:
   key = DateValues.time_key_string( time( 9, 30, 15 ) )

   assert key == '09:30:15'


def Test_DisplayTimeString_TestOnTheHour_ExpectDisplayClock() -> None:
   parsed = DateValues.parse_time_value( TIME_10_00_AM )

   display = DateValues.display_time_string( parsed )

   assert display == TIME_10_00_AM


def Test_DateKeyString_TestCalendarDate_ExpectIsoKey() -> None:
   key = DateValues.date_key_string( date( 2026, 11, 1 ) )

   assert key == '2026-11-01'


def Test_DisplayDateString_TestMonthDayYear_ExpectDisplayDate() -> None:
   display = DateValues.display_date_string( date( 2026, 6, 15 ) )

   assert display == JUNE_15_2026


def Test_DisplayTimeString_TestWithSeconds_ExpectSecondsKept() -> None:
   parsed = DateValues.parse_time_value( TEXT_1_45_30_PM )

   display = DateValues.display_time_string( parsed )

   assert display == TEXT_1_45_30_PM


def Test_TimeValueInSeconds_TestNone_ExpectNone() -> None:
   value = None

   seconds = DateValues.time_value_in_seconds( value )

   assert seconds is None


def Test_TimeValueInSeconds_TestHoursAndMinutes_ExpectSeconds() -> None:
   hours = 9
   minutes = 30
   value = DateValues.time_key_string( time( hours, minutes ) )

   seconds = DateValues.time_value_in_seconds( value )

   assert seconds == hours * 3600 + minutes * 60


def Test_TimeValueInSeconds_TestHoursMinutesSeconds_ExpectSeconds() -> None:
   hours = 9
   minutes = 30
   extra_seconds = 30
   value = DateValues.time_key_string( time( hours, minutes, extra_seconds ) )

   seconds = DateValues.time_value_in_seconds( value )

   assert seconds == hours * 3600 + minutes * 60 + extra_seconds


def Test_TimeValueInSeconds_TestAfternoonClock_ExpectSeconds() -> None:
   value = TIME_1_00_PM

   seconds = DateValues.time_value_in_seconds( value )

   assert seconds == DateValues.time_value_in_seconds(
      DateValues.parse_time_value( value ) )


def Test_TimeValueIsAtOrAfter_TestEqualTimes_ExpectTrue() -> None:
   same_time = TIME_10_30_AM

   is_at_or_after = DateValues.time_value_is_at_or_after( same_time, same_time )

   assert is_at_or_after


def Test_TimeValueIsAtOrAfter_TestLaterTime_ExpectTrue() -> None:
   later = TIME_10_30_AM
   earlier = TIME_10_15_AM

   is_at_or_after = DateValues.time_value_is_at_or_after( later, earlier )

   assert is_at_or_after is (
      DateValues.time_value_in_seconds( later )
      >= DateValues.time_value_in_seconds( earlier ) )


def Test_TimeValueIsAtOrAfter_TestEarlierTime_ExpectFalse() -> None:
   earlier = TIME_10_15_AM
   later = TIME_10_30_AM

   is_at_or_after = DateValues.time_value_is_at_or_after( earlier, later )

   assert is_at_or_after is (
      DateValues.time_value_in_seconds( earlier )
      >= DateValues.time_value_in_seconds( later ) )


def Test_TimeValueIsAtOrAfter_TestMissingLeft_ExpectFalse() -> None:
   left = None
   right = TIME_10_30_AM

   is_at_or_after = DateValues.time_value_is_at_or_after( left, right )

   assert is_at_or_after is False


def Test_TimeValueIsAtOrAfter_TestMissingRight_ExpectFalse() -> None:
   left = TIME_10_30_AM
   right = None

   is_at_or_after = DateValues.time_value_is_at_or_after( left, right )

   assert is_at_or_after is False


def Test_ScheduleTimeKeyFromSeconds_TestHoursAndMinutes_ExpectDisplayTime() -> None:
   hours = 9
   minutes = 30
   total_seconds = hours * 3600 + minutes * 60

   key = DateValues.schedule_time_key_from_seconds( total_seconds )

   assert key == DateValues.format_display_time_value( time( hours, minutes ) )


def Test_ScheduleTimeKeyFromSeconds_TestWithSeconds_ExpectDisplayTime() -> None:
   hours = 9
   minutes = 30
   extra_seconds = 30
   total_seconds = hours * 3600 + minutes * 60 + extra_seconds

   key = DateValues.schedule_time_key_from_seconds( total_seconds )

   assert key == DateValues.format_display_time_value(
      time( hours, minutes, extra_seconds ) )


@pytest.mark.parametrize(
   LEFT_RIGHT_EXPECTED,
   [
      ( date( 2026, 6, 15 ), None, True ),
      ( date( 2026, 6, 15 ), DATE_2026_06_15, True ),
      ( date( 2026, 6, 14 ), DATE_2026_06_15, False ),
      ( date( 2026, 6, 16 ), DATE_2026_06_14, True ),
   ]
)
def Test_is_date_on_or_after( left: date, right: Types.DateInput, expected: bool ) -> None:
   is_on_or_after = DateValues.is_date_on_or_after( left, right )

   assert is_on_or_after is expected


@pytest.mark.parametrize(
   LEFT_RIGHT_EXPECTED,
   [
      ( date( 2026, 6, 15 ), None, True ),
      ( date( 2026, 6, 15 ), DATE_2026_06_15, True ),
      ( date( 2026, 6, 16 ), DATE_2026_06_15, False ),
      ( date( 2026, 6, 14 ), DATE_2026_06_14, True ),
   ]
)
def Test_is_date_on_or_before( left: date, right: Types.DateInput, expected: bool ) -> None:
   is_on_or_before = DateValues.is_date_on_or_before( left, right )

   assert is_on_or_before is expected


@pytest.mark.parametrize(
   'target, start, end, expected',
   [
      ( date( 2026, 6, 15 ), None, None, True ),
      ( date( 2026, 6, 15 ), DATE_2026_06_15, DATE_2026_06_15, True ),
      ( date( 2026, 6, 14 ), DATE_2026_06_15, None, False ),
      ( date( 2026, 6, 16 ), None, DATE_2026_06_15, False )
   ]
)
def Test_is_date_in_range(
      target: date,
      start: Types.DateInput,
      end: Types.DateInput,
      expected: bool ) -> None:
   in_range = DateValues.is_date_in_range(
      target_date=target,
      start_date_value=start,
      end_date_value=end )

   assert in_range is expected


def Test_ParseTimeValue_TestDatetimeInput_ExpectTimeComponent() -> None:
   value = datetime( 2026, 6, 15, 14, 30, 45 )

   parsed = DateValues.parse_time_value( value )

   assert parsed == value.time()


def Test_ScheduleTimeKeyFromSeconds_TestInvalidSeconds_ExpectValueError() -> None:
   total_seconds = -1

   with pytest.raises( ValueError ):
      DateValues.schedule_time_key_from_seconds( total_seconds )


def Test_ScheduleTimeKeyFromMinutes_TestInvalidMinutes_ExpectValueError() -> None:
   minutes = -5

   with pytest.raises( ValueError ):
      DateValues.schedule_time_key_from_minutes( minutes )


def Test_AddMinutesToTime_TestZeroDuration_ExpectNone() -> None:
   start_time = TIME_10_00_AM
   minutes = 0

   result = DateValues.add_minutes_to_time( start_time, minutes )

   assert result is None


def Test_AddMinutesToTime_TestNegativeDuration_ExpectNone() -> None:
   start_time = TIME_10_00_AM
   minutes = -5

   result = DateValues.add_minutes_to_time( start_time, minutes )

   assert result is None


def Test_SubtractMinutesFromTime_TestBeforeAnchor_ExpectEarlierClock() -> None:
   anchor = TIME_10_00_AM
   minutes = 30
   expected = DateValues.schedule_time_key_from_minutes(
      DateValues.time_value_in_minutes( anchor ) - minutes )

   result = DateValues.subtract_minutes_from_time( anchor, minutes )

   assert result == expected


def Test_SubtractMinutesFromTime_TestMissingTime_ExpectNone() -> None:
   minutes = 30

   result = DateValues.subtract_minutes_from_time( None, minutes )

   assert result is None


def Test_SubtractMinutesFromTime_TestMissingMinutes_ExpectNone() -> None:
   anchor = TIME_10_00_AM

   result = DateValues.subtract_minutes_from_time( anchor, None )

   assert result is None


def Test_SubtractMinutesFromTime_TestZeroDuration_ExpectNone() -> None:
   anchor = TIME_10_00_AM
   minutes = 0

   result = DateValues.subtract_minutes_from_time( anchor, minutes )

   assert result is None


def Test_SubtractMinutesFromTime_TestNegativeDuration_ExpectNone() -> None:
   anchor = TIME_10_00_AM
   minutes = -5

   result = DateValues.subtract_minutes_from_time( anchor, minutes )

   assert result is None


def Test_NormalizeDateKey_TestInvalidDate_ExpectNone() -> None:
   value = 'not-a-date'

   date_key = DateValues.normalize_date_key( value )

   assert date_key is None


def Test_FormatDisplayDateValue_TestValidDate_ExpectMonthDayYear() -> None:
   value = DATE_2026_06_15
   parsed = DateValues.parse_date_value( value )

   display = DateValues.format_display_date_value( value )

   assert display == AppStringProvider.format(
      'format.pair',
      first=f'{ parsed.strftime( "%B" ) } { parsed.day }',
      second=parsed.year,
   )


def Test_FormatDisplayDateValue_TestInvalidDate_ExpectNone() -> None:
   value = None

   display = DateValues.format_display_date_value( value )

   assert display is None


def Test_FormatDisplayWeekday_TestValidDate_ExpectWeekdayMonthDayYear() -> None:
   value = DateValues.date_key_string( date( 2026, 11, 4 ) )
   parsed = DateValues.parse_date_value( value )

   display = DateValues.format_display_weekday( value )

   assert display == AppStringProvider.format(
      'format.pair',
      first=calendar.day_name[ parsed.weekday() ],
      second=DateValues.format_display_date_value( parsed ),
   )


def Test_Today_TestUtcAfterMidnight_ExpectEasternDate(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _Clock.instant = datetime( 2026, 11, 8, 0, 30, tzinfo=timezone.utc )

   monkeypatch.setattr( 'api.shared.date_values.datetime', _Clock )

   assert DateValues.today() == date( 2026, 11, 7 )


def Test_Today_TestAfterEasternMidnight_ExpectEasternDate(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _Clock.instant = datetime( 2026, 11, 8, 5, 30, tzinfo=timezone.utc )

   monkeypatch.setattr( 'api.shared.date_values.datetime', _Clock )

   assert DateValues.today() == date( 2026, 11, 8 )


def Test_FormatDisplayWeekday_TestInvalidDate_ExpectNone() -> None:
   value = None

   display = DateValues.format_display_weekday( value )

   assert display is None


def Test_ScheduleTimeKeyFromSeconds_TestFormatReturnsNone_ExpectValueError(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      DateValues,
      'format_display_time_value',
      lambda _time: None )

   with pytest.raises( ValueError, match='Invalid schedule time seconds' ):
      DateValues.schedule_time_key_from_seconds( 3600 )


def Test_ScheduleTimeKeyFromMinutes_TestFormatReturnsNone_ExpectValueError(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      DateValues,
      'format_display_time_value',
      lambda _time: None )

   with pytest.raises( ValueError, match='Invalid schedule time minutes' ):
      DateValues.schedule_time_key_from_minutes( 90 )


def Test_NormalizeDateKey_TestParseReturnsNone_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   value = DATE_2026_06_15
   monkeypatch.setattr(
      DateValues,
      'parse_date_value',
      lambda _value: None )

   date_key = DateValues.normalize_date_key( value )

   assert date_key is None
