from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.occurrences.guardians_talk_occurrence_builder import GuardiansTalkOccurrenceBuilder
from api.shared.date_values import DateValues


TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
OCCURRENCE_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )


def Test_Build_TestOccurrencePayload_ExpectMappedOccurrenceInput() -> None:
   occurrence_input = GuardiansTalkOccurrenceBuilder.build(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=OCCURRENCE_DATE,
      time=TALK_TIME,
      enclosure_name=None )

   assert occurrence_input.talk_name == TALK_NAME
   assert occurrence_input.location == TALK_LOCATION
   assert occurrence_input.occurrence_date == OCCURRENCE_DATE
   assert occurrence_input.talk_time == TALK_TIME
