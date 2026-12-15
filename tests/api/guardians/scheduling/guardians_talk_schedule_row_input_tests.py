from __future__ import annotations

from datetime import time

from api.guardians.scheduling.guardians_talk_schedule_row_input import GuardiansTalkScheduleRowInput
from api.shared.date_values import DateValues


WIRE_ROW = {
   'time': DateValues.time_key_string( time( 10, 0 ) ),
   'monday': True,
   'tuesday': False,
   'wednesday': True,
   'thursday': False,
   'friday': False,
   'saturday': False,
   'sunday': False,
}


def Test_FromWire_TestInvalidRow_ExpectNone() -> None:
   result = GuardiansTalkScheduleRowInput.from_wire( {} )

   assert result is None


def Test_FromWire_TestValidRow_ExpectMapsTalkTimeField() -> None:
   row = GuardiansTalkScheduleRowInput.from_wire( WIRE_ROW )

   assert row == GuardiansTalkScheduleRowInput(
      talk_time=DateValues.display_time_string( time( 10, 0 ) ),
      monday=True,
      tuesday=False,
      wednesday=True,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
   )


def Test_ParseRows_TestMultipleTimes_ExpectDistinctTalkTimes() -> None:
   rows = GuardiansTalkScheduleRowInput.parse_rows( [
      {
         'time': DateValues.time_key_string( time( 14, 0 ) ),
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
   ] )

   assert [ row.talk_time for row in rows ] == [ DateValues.display_time_string( time( 14, 0 ) ), DateValues.display_time_string( time( 15, 30 ) ) ]
