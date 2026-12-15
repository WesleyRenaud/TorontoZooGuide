from __future__ import annotations

import calendar
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from ..app_string_provider import AppStringProvider
from .enums.position import Position
from ..models.date_range import DateRange
from ..types import Types


class DateValues:
   EASTERN_TIME = ZoneInfo( 'America/Toronto' )
   SECONDS_PER_MINUTE = 60
   MINUTES_PER_HOUR = 60
   HOURS_PER_DAY = 24
   SECONDS_PER_HOUR = MINUTES_PER_HOUR * SECONDS_PER_MINUTE
   SECONDS_PER_DAY = HOURS_PER_DAY * SECONDS_PER_HOUR
   DISPLAY_TIME_FORMAT = '%I:%M %p'
   DISPLAY_TIME_WITH_SECONDS_FORMAT = '%I:%M:%S %p'
   TIME_KEY_FORMAT = '%H:%M'
   TIME_KEY_WITH_SECONDS_FORMAT = '%H:%M:%S'


   @staticmethod
   def parse_time_value( value: Types.TimeInput ) -> time | None:
      if value == None:
         return None

      if isinstance( value, datetime ):
         return value.time().replace( microsecond=0 )

      if isinstance( value, time ):
         return value.replace( microsecond=0 )

      value = str( value ).strip()

      if not value:
         return None

      for fmt in (
         DateValues.TIME_KEY_WITH_SECONDS_FORMAT,
         DateValues.TIME_KEY_FORMAT,
         DateValues.DISPLAY_TIME_FORMAT,
         DateValues.DISPLAY_TIME_WITH_SECONDS_FORMAT,
         '%I:%M%p',
         '%I:%M:%S%p',
      ):

         try:
            return datetime.strptime( value, fmt ).time()
         except ValueError:
            pass

      raise ValueError( f'Unsupported time format: { value }' )


   @staticmethod
   def display_time_string( value: time ) -> str:
      clock_format = (
         DateValues.DISPLAY_TIME_FORMAT
         if value.second == 0
         else DateValues.DISPLAY_TIME_WITH_SECONDS_FORMAT )

      return value.strftime( clock_format ).lstrip( '0' )


   @staticmethod
   def time_key_string( value: time ) -> str:
      clock_format = (
         DateValues.TIME_KEY_FORMAT
         if value.second == 0
         else DateValues.TIME_KEY_WITH_SECONDS_FORMAT )

      return value.strftime( clock_format )


   @staticmethod
   def format_display_time_value( value: Types.TimeInput ) -> str | None:
      parsed_time = DateValues.parse_time_value( value )

      if parsed_time == None:
         return None

      return DateValues.display_time_string( parsed_time )


   @staticmethod
   def time_value_in_seconds( value: Types.TimeInput ) -> int | None:
      parsed_time = DateValues.parse_time_value( value )

      if parsed_time == None:
         return None

      return (
         ( parsed_time.hour * DateValues.SECONDS_PER_HOUR )
         + ( parsed_time.minute * DateValues.SECONDS_PER_MINUTE )
         + parsed_time.second )


   @staticmethod
   def time_value_is_before(
         left: Types.TimeInput,
         right: Types.TimeInput ) -> bool:
      left_seconds = DateValues.time_value_in_seconds( left )
      right_seconds = DateValues.time_value_in_seconds( right )

      return (
         left_seconds is not None
         and right_seconds is not None
         and left_seconds < right_seconds )


   @staticmethod
   def time_value_is_after(
         left: Types.TimeInput,
         right: Types.TimeInput ) -> bool:
      left_seconds = DateValues.time_value_in_seconds( left )
      right_seconds = DateValues.time_value_in_seconds( right )

      return (
         left_seconds is not None
         and right_seconds is not None
         and left_seconds > right_seconds )


   @staticmethod
   def time_value_is_at_or_after(
         left: Types.TimeInput,
         right: Types.TimeInput ) -> bool:
      left_seconds = DateValues.time_value_in_seconds( left )
      right_seconds = DateValues.time_value_in_seconds( right )

      return (
         left_seconds is not None
         and right_seconds is not None
         and left_seconds >= right_seconds )


   @staticmethod
   def time_value_in_minutes( value: Types.TimeInput ) -> int | None:
      parsed_time = DateValues.parse_time_value( value )

      if parsed_time == None:
         return None

      return ( parsed_time.hour * DateValues.MINUTES_PER_HOUR ) + parsed_time.minute


   @staticmethod
   def schedule_time_key_from_seconds( total_seconds: int ) -> str:
      hours = total_seconds // DateValues.SECONDS_PER_HOUR
      minutes = ( total_seconds % DateValues.SECONDS_PER_HOUR ) // DateValues.SECONDS_PER_MINUTE
      seconds = total_seconds % DateValues.SECONDS_PER_MINUTE

      time_value = time(
         hour=hours,
         minute=minutes,
         second=seconds )
      formatted = DateValues.format_display_time_value( time_value )

      if formatted == None:
         raise ValueError( f'Invalid schedule time seconds: { total_seconds }' )

      return formatted


   @staticmethod
   def schedule_time_key_from_minutes( minutes: int ) -> str:
      hours = minutes // DateValues.MINUTES_PER_HOUR
      minute_value = minutes % DateValues.MINUTES_PER_HOUR
      formatted = DateValues.format_display_time_value(
         time( hour=hours, minute=minute_value ) )

      if formatted == None:
         raise ValueError( f'Invalid schedule time minutes: { minutes }' )

      return formatted


   @staticmethod
   def add_minutes_to_time( value: Types.TimeInput, minutes: int | None ) -> str | None:
      return DateValues._shift_time_by_minutes( value, minutes, forward=True )


   @staticmethod
   def subtract_minutes_from_time( value: Types.TimeInput, minutes: int | None ) -> str | None:
      return DateValues._shift_time_by_minutes( value, minutes, forward=False )


   @staticmethod
   def _shift_time_by_minutes(
         value: Types.TimeInput,
         minutes: int | None,
         *,
         forward: bool ) -> str | None:
      total_seconds = DateValues.time_value_in_seconds( value )

      if total_seconds == None or minutes == None or minutes <= 0:
         return None

      signed_seconds = (
         minutes * DateValues.SECONDS_PER_MINUTE
         if forward
         else -minutes * DateValues.SECONDS_PER_MINUTE )
      return DateValues.schedule_time_key_from_seconds(
         ( total_seconds + signed_seconds ) % DateValues.SECONDS_PER_DAY )


   @staticmethod
   def parse_date_value( value: Types.DateInput ) -> date | None:
      if value == None:
         return None

      if isinstance( value, date ) and not isinstance( value, datetime ):
         return value

      if isinstance( value, datetime ):
         return value.date()

      value = str( value ).strip()

      try:
         return date.fromisoformat( value )
      except ValueError:
         pass

      date_part = value.split( ' ' )[ Position.FIRST ]

      try:
         return date.fromisoformat( date_part )
      except ValueError:
         pass

      raise ValueError( f'Unsupported date format: { value }' )


   @staticmethod
   def normalize_date_key( value: Types.DateInput ) -> Types.DateKey | None:
      if value == None:
         return None

      if isinstance( value, str ) and value.strip() == '':
         return None

      try:
         parsed = DateValues.parse_date_value( value )
      except ValueError:
         return None

      if parsed == None:
         return None

      return DateValues.date_key_string( parsed )


   @staticmethod
   def today() -> date:
      return datetime.now( DateValues.EASTERN_TIME ).date()


   @staticmethod
   def date_key_string( value: date ) -> str:
      return value.isoformat()


   @staticmethod
   def today_date_key() -> Types.DateKey:
      return DateValues.date_key_string( datetime.now().date() )


   @staticmethod
   def resolve_open_ended_date_range(
         start_date: Types.DateInput,
         end_date: Types.DateInput ) -> DateRange:
      if not start_date:
         start_date = DateValues.today_date_key()

      return DateRange(
         start_date=DateValues.normalize_date_key( start_date ),
         end_date=DateValues.normalize_date_key( end_date ) )


   @staticmethod
   def display_date_string( value: date ) -> str:
      return AppStringProvider.format(
         'format.pair',
         first=f'{ value.strftime( "%B" ) } { value.day }',
         second=value.year,
      )


   @staticmethod
   def format_display_date_value( value: Types.DateInput ) -> str | None:
      parsed_date = DateValues.parse_date_value( value )

      if parsed_date == None:
         return None

      return DateValues.display_date_string( parsed_date )


   @staticmethod
   def format_display_weekday( value: Types.DateInput ) -> str | None:
      parsed_date = DateValues.parse_date_value( value )

      if parsed_date == None:
         return None

      return AppStringProvider.format(
         'format.pair',
         first=calendar.day_name[ parsed_date.weekday() ],
         second=DateValues.display_date_string( parsed_date ),
      )


   @staticmethod
   def normalize_schedule_time_key( value: Types.TimeInput ) -> str:
      return str( value or '' ).strip()


   @staticmethod
   def normalize_schedule_time( value: Types.TimeInput ) -> str | None:
      if value == None:
         return None

      try:
         return DateValues.format_display_time_value( value )
      except ValueError:
         return None


   @staticmethod
   def normalize_unique_schedule_times(
         values: list[ Types.TimeInput ] ) -> list[ str ]:
      unique_times: list[ str ] = []
      seen_seconds: set[ int ] = set()

      for value in values:
         normalized_time = DateValues.normalize_schedule_time( value )
         time_seconds = DateValues.time_value_in_seconds( normalized_time )

         if (
            normalized_time == None
            or time_seconds == None
            or time_seconds in seen_seconds
         ):
            continue

         seen_seconds.add( time_seconds )
         unique_times.append( normalized_time )

      return unique_times


   @staticmethod
   def normalize_itinerary_schedule_time( value: Types.TimeInput ) -> str | None:
      return DateValues.normalize_schedule_time( value )


   @staticmethod
   def is_date_on_or_after( date_value: Types.DateInput, boundary_value: Types.DateInput ) -> bool:
      if boundary_value is None:
         return True

      return DateValues.parse_date_value( date_value ) >= DateValues.parse_date_value( boundary_value )


   @staticmethod
   def is_date_on_or_before( date_value: Types.DateInput, boundary_value: Types.DateInput ) -> bool:
      if boundary_value is None:
         return True

      return DateValues.parse_date_value( date_value ) <= DateValues.parse_date_value( boundary_value )


   @staticmethod
   def is_date_in_range(
         target_date: Types.DateInput,
         start_date_value: Types.DateInput,
         end_date_value: Types.DateInput ) -> bool:
      return (
         DateValues.is_date_on_or_after( target_date, start_date_value )
         and DateValues.is_date_on_or_before( target_date, end_date_value )
      )


   @staticmethod
   def is_date_range_ordered( start_date_value: Types.DateInput, end_date_value: Types.DateInput ) -> bool:
      if end_date_value is None:
         return True

      return DateValues.parse_date_value( end_date_value ) >= DateValues.parse_date_value( start_date_value )
