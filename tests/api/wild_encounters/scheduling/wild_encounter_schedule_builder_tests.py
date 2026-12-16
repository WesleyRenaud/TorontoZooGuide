from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.shared.date_values import DateValues
from api.wild_encounters.scheduling.wild_encounter_schedule_builder import WildEncounterScheduleBuilder


ENCOUNTER_NAME = TestPlaces.encounters.GIRAFFE_FEEDING
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 8, 31 ) )
ENCOUNTER_TIME = DateValues.display_time_string( time( 14, 0 ) )
CUSTOM_MESSAGE = 'Encounter not offered today.'


def Test_Build_TestCustomMessage_ExpectMappedScheduleInput() -> None:
   schedule_input = WildEncounterScheduleBuilder.build(
      wild_encounter=ENCOUNTER_NAME,
      start_date=START_DATE,
      end_date=END_DATE,
      encounter_time=ENCOUNTER_TIME,
      monday=False,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=True,
      saturday=True,
      sunday=True,
      message=CUSTOM_MESSAGE )

   assert schedule_input.wild_encounter == ENCOUNTER_NAME
   assert schedule_input.start_date == START_DATE
   assert schedule_input.end_date == END_DATE
   assert schedule_input.encounter_time == ENCOUNTER_TIME
   assert schedule_input.friday is True
   assert schedule_input.message == CUSTOM_MESSAGE


def Test_Build_TestMissingMessage_ExpectDefaultNotScheduledMessage() -> None:
   schedule_input = WildEncounterScheduleBuilder.build(
      wild_encounter=ENCOUNTER_NAME,
      start_date=START_DATE,
      end_date=None,
      encounter_time=ENCOUNTER_TIME,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      message='' )

   assert schedule_input.end_date is None
   assert ENCOUNTER_NAME in schedule_input.message
