from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.wild_encounter_schedule_item_key import WildEncounterScheduleItemKey
from api.models.wild_encounter import WildEncounter
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.wild_encounters.itinerary.wild_encounter_itinerary_validator import WildEncounterItineraryValidator

AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST
TIME_8_45_AM = DateValues.display_time_string( time( 8, 45 ) )
WILD_ENCOUNTER_AFRICA_MEETING_SPOT = TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT
WILD_ENCOUNTER_EURASIA_MEETING_SPOT = TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT

KANGAROO_ENCOUNTER_TIME = DateValues.display_time_string( time( 15, 30 ) )

DAY_SCHEDULE = [
   WildEncounter(
      name='Kangaroo',
      meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
      link='https://example.com/kangaroo',
      start_time=DateValues.display_time_string( time( 9, 0 ) ),
      end_time=DateValues.display_time_string( time( 9, 45 ) ) ),
   WildEncounter(
      name=AFRICAN_RAINFOREST,
      meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
      link='https://example.com/rainforest',
      start_time=DateValues.display_time_string( time( 14, 0 ) ),
      end_time=DateValues.display_time_string( time( 14, 45 ) ) ),
]


def Test_ValidateForItinerary_TestCaseInsensitiveNames_ExpectSortedMatches() -> None:
   result = WildEncounterItineraryValidator.validate_for_itinerary(
      [
         WildEncounterScheduleItemKey( name=' kangaroo ', start_time=DateValues.time_key_string( time( 9, 0 ) ) ),
         WildEncounterScheduleItemKey( name='AFRICAN RAINFOREST', start_time=DateValues.time_key_string( time( 14, 0 ) ) ),
      ],
      DAY_SCHEDULE )

   assert [
      ( diff.name, diff.is_deleted )
      for diff in result
   ] == [
      ( 'Kangaroo', False ),
      ( AFRICAN_RAINFOREST, False ),
   ]


def Test_ValidateForItinerary_TestPreOpenEncounterTime_ExpectPreservedStartTime() -> None:
   result = WildEncounterItineraryValidator.validate_for_itinerary(
      [
         WildEncounterScheduleItemKey( name=AFRICAN_RAINFOREST, start_time=DateValues.time_key_string( time( 8, 45 ) ) ),
      ],
      [
         WildEncounter(
            name=AFRICAN_RAINFOREST,
            meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
            link='https://example.com/rainforest',
            start_time=TIME_8_45_AM,
            maximum_duration=45 ),
      ] )

   assert len( result ) == 1
   assert result[ Position.FIRST ].start_time == TIME_8_45_AM
   assert result[ Position.FIRST ].end_time == DateValues.display_time_string( time( 9, 30 ) )


def Test_ValidateForItinerary_TestKangarooAt330PmThursday_ExpectPreservedSchedule() -> None:
   day_schedule = [
      WildEncounter(
         name='Kangaroo',
         meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
         link='https://example.test/kangaroo',
         start_time=KANGAROO_ENCOUNTER_TIME,
         maximum_duration=45,
         is_available=True ),
   ]

   result = WildEncounterItineraryValidator.validate_for_itinerary(
      [
         WildEncounterScheduleItemKey(
            name='Kangaroo',
            start_time=KANGAROO_ENCOUNTER_TIME ),
      ],
      day_schedule )

   assert len( result ) == 1
   assert result[ Position.FIRST ].name == 'Kangaroo'
   assert result[ Position.FIRST ].is_deleted is False
   assert result[ Position.FIRST ].start_time == KANGAROO_ENCOUNTER_TIME
   assert result[ Position.FIRST ].end_time == DateValues.display_time_string( time( 16, 15 ) )
