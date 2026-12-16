from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.wild_encounter import WildEncounter
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.wild_encounters.data_access.wild_encounter_schedule_record import WildEncounterScheduleRecord
from api.wild_encounters.scheduling.wild_encounter_day_schedule_builder import WildEncounterDayScheduleBuilder

AVAILABLE_ENCOUNTER = 'Available Encounter'
EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS
GIRAFFE_FEEDING = TestPlaces.encounters.GIRAFFE_FEEDING
WILD_ENCOUNTER_EURASIA_MEETING_SPOT = TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT

STATION_COORD = 0.0
MONDAY_VISIT_DATE = date( 2026, 6, 15 )
TUESDAY_VISIT_DATE = date( 2026, 6, 16 )
OUTSIDE_SCHEDULE_VISIT_DATE = date( 2026, 7, 9 )
ENCOUNTER_TIME = DateValues.display_time_string( time( 14, 0 ) )
KANGAROO_ENCOUNTER_TIME = DateValues.display_time_string( time( 15, 30 ) )
MAXIMUM_DURATION = 45


def _schedule_record(
      *,
      monday: bool = True,
      tuesday: bool = False,
      is_cancelled: bool = False,
      encounter_time: str = ENCOUNTER_TIME ) -> WildEncounterScheduleRecord:
   return WildEncounterScheduleRecord(
      name=GIRAFFE_FEEDING,
      meeting_spot=TestPlaces.exhibits.AFRICA_SAVANNA,
      link='https://example.com',
      maximum_duration=MAXIMUM_DURATION,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      region='Africa',
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 1 ) ),
      schedule_end_date=DateValues.date_key_string( date( 2026, 9, 30 ) ),
      monday=monday,
      tuesday=tuesday,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      encounter_time=encounter_time,
      is_cancelled=is_cancelled )


def _kangaroo_schedule_record() -> WildEncounterScheduleRecord:
   return WildEncounterScheduleRecord(
      name='Kangaroo',
      meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
      link='https://example.test',
      maximum_duration=MAXIMUM_DURATION,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      region=EURASIA_WILDS,
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 28 ) ),
      schedule_end_date=DateValues.date_key_string( date( 2026, 7, 5 ) ),
      monday=True,
      tuesday=True,
      wednesday=True,
      thursday=True,
      friday=True,
      saturday=True,
      sunday=True,
      encounter_time=KANGAROO_ENCOUNTER_TIME,
      is_cancelled=False )


def _active_kangaroo_schedule_record() -> WildEncounterScheduleRecord:
   return WildEncounterScheduleRecord(
      name='Kangaroo',
      meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
      link='https://example.test',
      maximum_duration=MAXIMUM_DURATION,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      region=EURASIA_WILDS,
      schedule_start_date=DateValues.date_key_string( date( 2026, 7, 6 ) ),
      schedule_end_date=None,
      monday=True,
      tuesday=True,
      wednesday=True,
      thursday=True,
      friday=True,
      saturday=True,
      sunday=True,
      encounter_time=KANGAROO_ENCOUNTER_TIME,
      is_cancelled=False )


def _wild_encounter(
      *,
      name: str,
      is_available: bool ) -> WildEncounter:
   return WildEncounter(
      name=name,
      meeting_spot='Africa',
      link='',
      is_available=is_available )


def Test_BuildForTargetDate_TestMultipleTimesOnSameDay_ExpectAvailableEncounters() -> None:
   encounters = WildEncounterDayScheduleBuilder.build_for_target_date(
      [
         _schedule_record(),
         _schedule_record( encounter_time=KANGAROO_ENCOUNTER_TIME ),
      ],
      MONDAY_VISIT_DATE )

   available_times = sorted(
      encounter.start_time
      for encounter in encounters
      if encounter.is_available )

   assert available_times == [ ENCOUNTER_TIME, KANGAROO_ENCOUNTER_TIME ]


def Test_BuildForTargetDate_TestMatchingWeekday_ExpectAvailableEncounter() -> None:
   encounters = WildEncounterDayScheduleBuilder.build_for_target_date(
      [ _schedule_record() ],
      MONDAY_VISIT_DATE )

   assert len( encounters ) == 1
   assert encounters[ Position.FIRST ].name == GIRAFFE_FEEDING
   assert encounters[ Position.FIRST ].is_available is True
   assert encounters[ Position.FIRST ].unavailable_message is None
   assert encounters[ Position.FIRST ].end_time == DateValues.display_time_string( time( 14, 45 ) )


def Test_BuildForTargetDate_TestWrongWeekday_ExpectUnavailableEncounter() -> None:
   encounters = WildEncounterDayScheduleBuilder.build_for_target_date(
      [ _schedule_record() ],
      TUESDAY_VISIT_DATE )

   assert encounters[ Position.FIRST ].is_available is False
   assert encounters[ Position.FIRST ].name in encounters[ Position.FIRST ].unavailable_message


def Test_BuildForTargetDate_TestCancelledEncounter_ExpectUnavailableEncounter() -> None:
   encounters = WildEncounterDayScheduleBuilder.build_for_target_date(
      [ _schedule_record( is_cancelled=True ) ],
      MONDAY_VISIT_DATE )

   assert encounters[ Position.FIRST ].is_available is False
   assert GIRAFFE_FEEDING in encounters[ Position.FIRST ].unavailable_message


def Test_BuildForTargetDate_TestVisitDateOutsideScheduleRange_ExpectUnavailableEncounter() -> None:
   encounters = WildEncounterDayScheduleBuilder.build_for_target_date(
      [ _kangaroo_schedule_record() ],
      OUTSIDE_SCHEDULE_VISIT_DATE )

   assert len( encounters ) == 1
   assert encounters[ Position.FIRST ].is_available is False
   assert encounters[ Position.FIRST ].unavailable_message is not None


def Test_BuildForTargetDate_TestActiveKangarooThursday_ExpectAvailableEncounter() -> None:
   encounters = WildEncounterDayScheduleBuilder.build_for_target_date(
      [ _active_kangaroo_schedule_record() ],
      OUTSIDE_SCHEDULE_VISIT_DATE )

   assert len( encounters ) == 1
   assert encounters[ Position.FIRST ].name == 'Kangaroo'
   assert encounters[ Position.FIRST ].is_available is True
   assert encounters[ Position.FIRST ].start_time == KANGAROO_ENCOUNTER_TIME
   assert encounters[ Position.FIRST ].end_time == DateValues.display_time_string( time( 16, 15 ) )


def Test_FilterAvailable_TestMixedAvailability_ExpectAvailableOnly() -> None:
   wild_encounters = [
      _wild_encounter( name=AVAILABLE_ENCOUNTER, is_available=True ),
      _wild_encounter( name='Unavailable Encounter', is_available=False ),
   ]

   available_encounters = WildEncounterDayScheduleBuilder.filter_available( wild_encounters )

   assert [ encounter.name for encounter in available_encounters ] == [ AVAILABLE_ENCOUNTER ]
