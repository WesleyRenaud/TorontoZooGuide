from __future__ import annotations

from datetime import time

from api.itinerary.domain.itinerary_adjustment import ItineraryAdjustment
from api.itinerary.domain.itinerary_adjustment_reason import ItineraryAdjustmentReason
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryAdjustmentType


def Test_ToDict_TestArrivalAdjustment_ExpectWireShape() -> None:
   previous_value = DateValues.display_time_string( time( 9, 15 ) )
   value = DateValues.time_key_string( time( 9, 30 ) )
   adjustment = ItineraryAdjustment(
      type=ItineraryAdjustmentType.ARRIVAL_TIME_ADJUSTED,
      field='arrivalTime',
      previous_value=previous_value,
      value=value,
      reason=ItineraryAdjustmentReason.ARRIVAL_OUTSIDE_ADMISSION_HOURS )

   result = adjustment.to_dict()

   assert result[ 'type' ] == adjustment.type.value
   assert result[ 'field' ] == adjustment.field
   assert result[ 'previous_value' ] == adjustment.previous_value
   assert result[ 'value' ] == adjustment.value
   assert result[ 'reason' ] == adjustment.reason.value
