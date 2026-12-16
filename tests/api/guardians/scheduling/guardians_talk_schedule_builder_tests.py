from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.scheduling.guardians_talk_schedule_builder import GuardiansTalkScheduleBuilder
from api.shared.date_values import DateValues


TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 9, 30 ) )
TALK_TIME = DateValues.display_time_string( time( 11, 0 ) )
CUSTOM_MESSAGE = 'No talk scheduled today.'


def Test_Build_TestCustomMessage_ExpectMappedScheduleInput() -> None:
   schedule_input = GuardiansTalkScheduleBuilder.build(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      talk_time=TALK_TIME,
      monday=True,
      tuesday=False,
      wednesday=True,
      thursday=False,
      friday=True,
      saturday=False,
      sunday=False,
      message=CUSTOM_MESSAGE,
      enclosure_name=None )

   assert schedule_input.talk_name == TALK_NAME
   assert schedule_input.location == TALK_LOCATION
   assert schedule_input.start_date == START_DATE
   assert schedule_input.end_date == END_DATE
   assert schedule_input.talk_time == TALK_TIME
   assert schedule_input.monday is True
   assert schedule_input.friday is True
   assert schedule_input.message == CUSTOM_MESSAGE


def Test_Build_TestMissingMessage_ExpectDefaultNotScheduledMessage() -> None:
   schedule_input = GuardiansTalkScheduleBuilder.build(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=None,
      talk_time=TALK_TIME,
      monday=False,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      message='',
      enclosure_name=None )

   assert schedule_input.end_date is None
   assert TALK_NAME in schedule_input.message
   assert TALK_LOCATION in schedule_input.message
