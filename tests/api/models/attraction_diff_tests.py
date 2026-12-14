from __future__ import annotations

from datetime import time

from api.models.attraction_diff import AttractionDiff
from api.shared.date_values import DateValues


def Test_ToDict_TestFields_ExpectFrontendShape() -> None:
   diff = AttractionDiff(
      name='Conservation Carousel',
      old_likelihood=70,
      new_likelihood=50,
      start_time=DateValues.display_time_string( time( 11, 0 ) ),
      end_time=DateValues.display_time_string( time( 11, 20 ) ) )

   result = diff.to_dict()

   assert result[ 'name' ] == diff.name
   assert result[ 'old_likelihood' ] == diff.old_likelihood
   assert result[ 'new_likelihood' ] == diff.new_likelihood
   assert result[ 'start_time' ] == diff.start_time
   assert result[ 'end_time' ] == diff.end_time
