from __future__ import annotations

from datetime import date
from datetime import time

from api.itinerary.results.itinerary_time_set_result import ItineraryTimeSetResult
from api.models import Itinerary
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType


DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )


def Test_Success_TestSuccessStatus_ExpectTrue() -> None:
   date = DATE_2026_06_15
   arrival_time = DateValues.display_time_string( time( 9, 45 ) )
   result = ItineraryTimeSetResult(
      itinerary=Itinerary( date=date, arrival_time=arrival_time ) )

   success = result.success

   assert success is True


def Test_Success_TestFailureStatus_ExpectFalse() -> None:
   result = ItineraryTimeSetResult(
      status=ItineraryErrorType.TIME_OUT_OF_BOUNDS )

   success = result.success

   assert success is False
