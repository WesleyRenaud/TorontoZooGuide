from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.date_values import DateValues
from api.shared.value_conversion import ValueConversion


def Test_ToDict_TestBooleanFlag_ExpectFrontendShape() -> None:
   diff = GuardiansTalkDiff(
      name='Gorilla Talk',
      is_deleted=1,
      start_time=DateValues.display_time_string( time( 13, 0 ) ),
      end_time=DateValues.display_time_string( time( 13, 20 ) ),
      location=TestPlaces.exhibits.AFRICAN_RAINFOREST )

   result = diff.to_dict()

   assert result[ 'name' ] == diff.name
   assert result[ 'is_deleted' ] is ValueConversion.as_boolean( diff.is_deleted )
   assert result[ 'start_time' ] == diff.start_time
   assert result[ 'end_time' ] == diff.end_time
   assert result[ 'location' ] == diff.location
