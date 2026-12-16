from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.shared.api_error_response_applier import ApiErrorResponseApplier
from api.shared.api_operation_failure import ApiOperationFailure
from api.shared.date_values import DateValues
from api.shared.enums.api_error_type import ApiErrorType

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

def Test_ApplyError_TestParams_ExpectApiErrorTypeAndParams() -> None:
   response: dict[ str, object ] = { 'success': False }
   error_type = ApiErrorType.COULD_NOT_SET_GUARDIANS_TALK_SCHEDULE
   talk = AFRICAN_LION
   location = AFRICA_SAVANNA

   ApiErrorResponseApplier.apply_error(
      response,
      error_type,
      talk=talk,
      location=location )

   assert response[ 'apiErrorType' ] == error_type.value
   assert response[ 'apiErrorParams' ] == {
      'talk': talk,
      'location': location,
   }


def Test_ApplyFailure_TestOperationFailure_ExpectAppliesFailureFields() -> None:
   response: dict[ str, object ] = { 'success': False }
   failure = ApiOperationFailure(
      error_type=ApiErrorType.GUARDIANS_TALK_OCCURRENCE_ALREADY_EXISTS,
      params={
         'talk': AFRICAN_LION,
         'location': AFRICA_SAVANNA,
         'date': DateValues.date_key_string( date( 2026, 6, 20 ) ),
         'talkTime': DateValues.display_time_string( time( 15, 0 ) ),
      } )

   ApiErrorResponseApplier.apply_failure( response, failure )

   assert response[ 'apiErrorType' ] == failure.error_type.value
   assert response[ 'apiErrorParams' ] == failure.params
