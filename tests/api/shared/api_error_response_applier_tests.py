from __future__ import annotations

from api.shared.api_error_response_applier import ApiErrorResponseApplier
from api.shared.api_operation_failure import ApiOperationFailure
from api.shared.enums.api_error_type import ApiErrorType

AFRICAN_LION = 'African Lion'
AFRICA_SAVANNA = 'Africa Savanna'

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
         'date': '2026-06-20',
         'talkTime': '3:00 PM',
      } )

   ApiErrorResponseApplier.apply_failure( response, failure )

   assert response[ 'apiErrorType' ] == failure.error_type.value
   assert response[ 'apiErrorParams' ] == failure.params
