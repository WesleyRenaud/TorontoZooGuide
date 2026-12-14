from __future__ import annotations

from datetime import date

from api.shared.date_values import DateValues
from api.shared.opening_schedule_weekday_fields_builder import OpeningScheduleWeekdayFieldsBuilder


LOCATION_NAME = 'Beavertails'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 9, 30 ) )
CUSTOM_MESSAGE = 'Closed on weekdays this season.'


def Test_Build_TestWeekdayFlags_ExpectMappedFields() -> None:
   monday = True
   tuesday = False
   wednesday = True
   thursday = False
   friday = True
   saturday = False
   sunday = True
   holidays_only = False

   fields = OpeningScheduleWeekdayFieldsBuilder.build(
      name=LOCATION_NAME,
      start_date=START_DATE,
      end_date=END_DATE,
      monday=monday,
      tuesday=tuesday,
      wednesday=wednesday,
      thursday=thursday,
      friday=friday,
      saturday=saturday,
      sunday=sunday,
      holidays_only=holidays_only,
      message=CUSTOM_MESSAGE )

   assert fields.start_date == START_DATE
   assert fields.end_date == END_DATE
   assert fields.monday is monday
   assert fields.tuesday is tuesday
   assert fields.wednesday is wednesday
   assert fields.thursday is thursday
   assert fields.friday is friday
   assert fields.saturday is saturday
   assert fields.sunday is sunday
   assert fields.holidays_only is holidays_only
   assert fields.message == CUSTOM_MESSAGE


def Test_Build_TestMissingMessage_ExpectDefaultNotOpenMessage() -> None:
   fields = OpeningScheduleWeekdayFieldsBuilder.build(
      name=LOCATION_NAME,
      start_date=START_DATE,
      end_date=None,
      monday=False,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=True,
      message='' )

   assert fields.end_date is None
   assert LOCATION_NAME in fields.message
