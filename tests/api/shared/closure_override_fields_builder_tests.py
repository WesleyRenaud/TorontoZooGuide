from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.shared.closure_override_fields_builder import ClosureOverrideFieldsBuilder
from api.shared.date_values import DateValues


LOCATION_NAME = TestPlaces.restaurants.AFRICA_RESTAURANT
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 7 ) )
CUSTOM_MESSAGE = 'Closed for a private event.'


def Test_Build_TestCustomMessage_ExpectClosedOverrideFields() -> None:
   fields = ClosureOverrideFieldsBuilder.build(
      name=LOCATION_NAME,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CUSTOM_MESSAGE )

   assert fields.start_date == START_DATE
   assert fields.end_date == END_DATE
   assert fields.is_closed is True
   assert fields.message == CUSTOM_MESSAGE


def Test_Build_TestMissingMessage_ExpectDefaultClosedMessage() -> None:
   fields = ClosureOverrideFieldsBuilder.build(
      name=LOCATION_NAME,
      start_date=START_DATE,
      end_date=None,
      message='' )

   assert fields.end_date is None
   assert LOCATION_NAME in fields.message
