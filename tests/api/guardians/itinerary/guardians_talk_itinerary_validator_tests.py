from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.itinerary.guardians_talk_itinerary_validator import GuardiansTalkItineraryValidator
from api.itinerary.data_access.itinerary_guardians_talk_input import ItineraryGuardiansTalkInput
from api.models.guardians_talk import GuardiansTalk
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AMUR_TIGER = TestPlaces.animals.AMUR_TIGER
TIME_15_00 = DateValues.time_key_string( time( 15, 0 ) )
TIME_15_30 = DateValues.time_key_string( time( 15, 30 ) )

CARIBOU_TALK = 'Caribou'


DAY_SCHEDULE = [
   GuardiansTalk(
      name=AFRICAN_LION,
      location=TestPlaces.exhibits.AFRICA_SAVANNA,
      x_coord=0.0,
      y_coord=0.0,
      start_time=DateValues.display_time_string( time( 10, 0 ) ),
      end_time=DateValues.display_time_string( time( 10, 30 ) ) ),
   GuardiansTalk(
      name=AMUR_TIGER,
      location=TestPlaces.exhibits.EURASIA_WILDS,
      x_coord=1.0,
      y_coord=1.0,
      start_time=DateValues.display_time_string( time( 9, 0 ) ),
      end_time=DateValues.display_time_string( time( 9, 30 ) ) ),
]


def Test_ValidateForItinerary_TestCaseInsensitiveNames_ExpectSortedMatches() -> None:
   result = GuardiansTalkItineraryValidator.validate_for_itinerary(
      [
         ItineraryGuardiansTalkInput( name=' african lion ', start_time=DateValues.time_key_string( time( 10, 0 ) ) ),
         ItineraryGuardiansTalkInput( name='AMUR TIGER', start_time=DateValues.time_key_string( time( 9, 0 ) ) ),
      ],
      DAY_SCHEDULE )

   assert [ diff.name for diff in result if not diff.is_deleted ] == [
      AFRICAN_LION,
      AMUR_TIGER,
   ]


def Test_ValidateForItinerary_TestTalkNotOnDaySchedule_ExpectDeletedDiff() -> None:
   result = GuardiansTalkItineraryValidator.validate_for_itinerary(
      [
         ItineraryGuardiansTalkInput(
            name=CARIBOU_TALK,
            start_time=TIME_15_00,
            end_time=TIME_15_30,
         ),
      ],
      [] )

   assert len( result ) == 1
   assert result[ Position.FIRST ].name == CARIBOU_TALK
   assert result[ Position.FIRST ].is_deleted is True
   assert result[ Position.FIRST ].start_time == TIME_15_00
   assert result[ Position.FIRST ].end_time == TIME_15_30
