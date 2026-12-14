from __future__ import annotations

from datetime import date
from datetime import time

from api.itinerary.results.itinerary_path_builder import ItineraryPathBuilder
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_time_set_result import ItineraryTimeSetResult
from api.itinerary.results.itinerary_time_set_result_response_builder import ItineraryTimeSetResultResponseBuilder
from api.models import Itinerary
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.itinerary_config_builder import ItineraryConfigBuilder


VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )


def Test_ToDict_TestItinerary_ExpectPayload() -> None:
   arrival_time = DateValues.display_time_string( time( 9, 45 ) )
   result = ItineraryTimeSetResult(
      itinerary=Itinerary(
         date=VISIT_DATE,
         arrival_time=arrival_time,
      ) )

   payload = ItineraryTimeSetResultResponseBuilder.to_dict( result )

   assert payload[ 'status' ] == result.status.value
   assert payload[ 'reasons' ] == []
   assert payload[ 'suppressed_warnings' ] == []
   assert payload[ 'itinerary_config' ] == ItineraryConfigBuilder.to_dict()
   assert payload[ 'itinerary_path' ] == ItineraryPathBuilder.build( None )
   assert payload[ 'itinerary' ] == result.itinerary.to_dict()


def Test_ToDict_TestReasons_ExpectSerializedReasons() -> None:
   reason = ItineraryResultReason(
      code=ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS )
   result = ItineraryTimeSetResult(
      status=ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
      reasons=[ reason ] )

   payload = ItineraryTimeSetResultResponseBuilder.to_dict( result )

   assert payload[ 'reasons' ] == [ reason.to_dict() ]
   assert payload[ 'status' ] == result.status.value


def Test_ToDict_TestNoItinerary_ExpectOmittedItinerary() -> None:
   result = ItineraryTimeSetResult()

   payload = ItineraryTimeSetResultResponseBuilder.to_dict( result )

   assert 'itinerary' not in payload
   assert payload[ 'itinerary_path' ] == ItineraryPathBuilder.build( None )


def Test_ToDict_TestSuppressedWarnings_ExpectWarningValues() -> None:
   result = ItineraryTimeSetResult(
      suppressed_warnings=[
         ItineraryErrorType.EARLY_ADMISSION_REQUIRES_MEMBERSHIP,
      ],
      itinerary=Itinerary( date=VISIT_DATE ),
   )

   payload = ItineraryTimeSetResultResponseBuilder.to_dict( result )

   assert payload[ 'suppressed_warnings' ] == [
      warning.value for warning in result.suppressed_warnings
   ]


def Test_ToDict_TestExtraPayload_ExpectMerged() -> None:
   result = ItineraryTimeSetResult()
   extra = { 'custom_flag': True }

   payload = ItineraryTimeSetResultResponseBuilder.to_dict(
      result,
      extra=extra,
   )

   assert payload[ 'custom_flag' ] is extra[ 'custom_flag' ]
   assert 'itinerary' not in payload
