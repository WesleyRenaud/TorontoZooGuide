from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItinerarySaveIssueItemType


def Test_ToDict_TestReasonWithoutItems_ExpectCodeOnly() -> None:
   reason = ItineraryResultReason(
      code=ItineraryErrorType.ITEM_NOT_ON_ITINERARY )

   result = reason.to_dict()

   assert result[ 'code' ] == reason.code.value
   assert result[ 'items' ] == []


def Test_ToDict_TestReasonWithItems_ExpectSerializedItems() -> None:
   issue_item = ItinerarySaveIssueItem(
      name=TestPlaces.animals.AFRICAN_LION,
      start_time=DateValues.display_time_string( time( 14, 0 ) ),
      end_time=DateValues.display_time_string( time( 14, 30 ) ),
      item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK,
      location=TestPlaces.exhibits.AFRICA_SAVANNA )
   reason = ItineraryResultReason(
      code=ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
      items=[ issue_item ] )

   result = reason.to_dict()

   assert result[ 'code' ] == reason.code.value
   assert result[ 'items' ] == [ issue_item.to_dict() ]
