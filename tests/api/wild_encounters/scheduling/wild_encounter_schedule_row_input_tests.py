from __future__ import annotations

from datetime import time

from api.shared.date_values import DateValues
from api.wild_encounters.scheduling.wild_encounter_schedule_row_input import WildEncounterScheduleRowInput

TIME_14_00 = DateValues.time_key_string( time( 14, 0 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_3_30_PM = DateValues.display_time_string( time( 15, 30 ) )

WIRE_ROW = {
   'time': TIME_14_00,
   'monday': True,
   'tuesday': False,
   'wednesday': True,
   'thursday': False,
   'friday': True,
   'saturday': False,
   'sunday': True,
}


def Test_FromWire_TestValidRow_ExpectMapsEncounterTimeField() -> None:
   row = WildEncounterScheduleRowInput.from_wire( WIRE_ROW )

   assert row == WildEncounterScheduleRowInput(
      encounter_time=TIME_2_00_PM,
      monday=True,
      tuesday=False,
      wednesday=True,
      thursday=False,
      friday=True,
      saturday=False,
      sunday=True,
   )


def Test_ParseRows_TestEquivalentTimeFormats_ExpectDistinctEncounterTimes() -> None:
   rows = WildEncounterScheduleRowInput.parse_rows( [
      {
         'time': TIME_3_30_PM,
         'monday': True,
         'tuesday': False,
         'wednesday': False,
         'thursday': False,
         'friday': False,
         'saturday': False,
         'sunday': False,
      },
      {
         'time': DateValues.time_key_string( time( 15, 30 ) ),
         'monday': True,
         'tuesday': False,
         'wednesday': False,
         'thursday': False,
         'friday': False,
         'saturday': False,
         'sunday': False,
      },
      {
         'time': TIME_14_00,
         'monday': True,
         'tuesday': False,
         'wednesday': False,
         'thursday': False,
         'friday': False,
         'saturday': False,
         'sunday': False,
      },
   ] )

   assert [ row.encounter_time for row in rows ] == [ TIME_3_30_PM, TIME_2_00_PM ]


def Test_FromWire_TestInvalidRow_ExpectNone() -> None:
   result = WildEncounterScheduleRowInput.from_wire( {} )

   assert result is None
