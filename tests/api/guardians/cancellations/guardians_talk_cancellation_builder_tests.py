from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.cancellations.guardians_talk_cancellation_builder import GuardiansTalkCancellationBuilder
from api.shared.date_values import DateValues


TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
CANCELLATION_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )


def Test_Build_TestTalkCancellation_ExpectMapsFields() -> None:
   cancellation = GuardiansTalkCancellationBuilder.build(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=CANCELLATION_DATE,
      time=TALK_TIME,
      enclosure_name=None )

   assert cancellation.talk_name == TALK_NAME
   assert cancellation.location == TALK_LOCATION
   assert cancellation.cancellation_date == CANCELLATION_DATE
   assert cancellation.talk_time == TALK_TIME
