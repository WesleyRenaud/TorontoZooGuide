from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.value_conversion import ValueConversion


def Test_ToDict_TestBooleanFlag_ExpectFrontendShape() -> None:
   diff = WildEncounterDiff(
      name='Kangaroo',
      is_deleted=0,
      start_time=DateValues.display_time_string( time( 14, 0 ) ),
      end_time=DateValues.display_time_string( time( 14, 30 ) ),
      meeting_spot=TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
      link='https://example.test/kangaroo' )

   result = diff.to_dict()

   assert result[ 'name' ] == diff.name
   assert result[ 'is_deleted' ] is ValueConversion.as_boolean( diff.is_deleted )
   assert result[ 'start_time' ] == diff.start_time
   assert result[ 'end_time' ] == diff.end_time
   assert result[ 'meeting_spot' ] == diff.meeting_spot
   assert result[ 'link' ] == diff.link
