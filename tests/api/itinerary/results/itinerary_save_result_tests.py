from __future__ import annotations

from datetime import date

from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.models import Itinerary
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType

DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )

def Test_Success_TestSuccessStatus_ExpectTrue() -> None:
   date = DATE_2026_06_15
   result = ItinerarySaveResult( itinerary=Itinerary( date=date ) )

   success = result.success

   assert success is True


def Test_Success_TestFailureStatus_ExpectFalse() -> None:
   date = DATE_2026_06_15
   result = ItinerarySaveResult(
      status=ItineraryErrorType.ITEM_NOT_ON_ITINERARY,
      itinerary=Itinerary( date=date ) )

   success = result.success

   assert success is False
