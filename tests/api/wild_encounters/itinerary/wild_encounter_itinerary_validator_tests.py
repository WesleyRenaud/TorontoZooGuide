from __future__ import annotations

from api.itinerary.wild_encounter_schedule_item_key import WildEncounterScheduleItemKey
from api.models.wild_encounter import WildEncounter
from api.shared.enums.position import Position
from api.wild_encounters.itinerary.wild_encounter_itinerary_validator import WildEncounterItineraryValidator

AFRICAN_RAINFOREST = 'African Rainforest'
TIME_8_45_AM = '8:45 AM'
WILD_ENCOUNTER_AFRICA_MEETING_SPOT = 'Wild Encounter - Africa Meeting Spot'
WILD_ENCOUNTER_EURASIA_MEETING_SPOT = 'Wild Encounter - Eurasia Meeting Spot'

KANGAROO_ENCOUNTER_TIME = '3:30 PM'

DAY_SCHEDULE = [
   WildEncounter(
      name='Kangaroo',
      meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
      link='https://example.com/kangaroo',
      start_time='9:00 AM',
      end_time='9:45 AM' ),
   WildEncounter(
      name=AFRICAN_RAINFOREST,
      meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
      link='https://example.com/rainforest',
      start_time='2:00 PM',
      end_time='2:45 PM' ),
]


def Test_ValidateForItinerary_TestCaseInsensitiveNames_ExpectSortedMatches() -> None:
   result = WildEncounterItineraryValidator.validate_for_itinerary(
      [
         WildEncounterScheduleItemKey( name=' kangaroo ', start_time='09:00' ),
         WildEncounterScheduleItemKey( name='AFRICAN RAINFOREST', start_time='14:00' ),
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
         WildEncounterScheduleItemKey( name=AFRICAN_RAINFOREST, start_time='08:45' ),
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
   assert result[ Position.FIRST ].end_time == '9:30 AM'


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
   assert result[ Position.FIRST ].end_time == '4:15 PM'
