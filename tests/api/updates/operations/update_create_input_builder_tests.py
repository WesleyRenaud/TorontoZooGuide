from __future__ import annotations

from datetime import date

from api.shared.date_values import DateValues
from api.updates.domain.update_type import UpdateType
from api.updates.domain.update_type_value_normalizer import UpdateTypeValueNormalizer
from api.updates.operations.update_create_input_builder import UpdateCreateInputBuilder


UPDATE_TITLE = 'New baby giraffe'
UPDATE_DESCRIPTION = 'Come meet the new calf.'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )


def Test_Normalize_TestDisplayValue_ExpectCanonicalUpdateType() -> None:
   value = UpdateType.NEW_ARRIVAL.value

   normalized = UpdateTypeValueNormalizer.normalize( value )

   assert normalized == UpdateType.NEW_ARRIVAL.value


def Test_Normalize_TestAlias_ExpectCanonicalUpdateType() -> None:
   alias = 'animal_arrival'

   normalized = UpdateTypeValueNormalizer.normalize( alias )

   assert normalized == UpdateType.NEW_ARRIVAL.value


def Test_Build_TestValidPayload_ExpectNormalizedCreateInput() -> None:
   update_type = UpdateType.NEW_ARRIVAL.value

   create_input = UpdateCreateInputBuilder.build(
      title=UPDATE_TITLE,
      description=UPDATE_DESCRIPTION,
      update_type=update_type,
      start_date=START_DATE,
      end_date=END_DATE )

   assert create_input is not None
   assert create_input.title == UPDATE_TITLE
   assert create_input.update_type == update_type
   assert create_input.start_date == START_DATE
   assert create_input.end_date == END_DATE


def Test_Build_TestInvalidDateRange_ExpectNone() -> None:
   start_date = END_DATE
   end_date = START_DATE

   create_input = UpdateCreateInputBuilder.build(
      title=UPDATE_TITLE,
      description=UPDATE_DESCRIPTION,
      update_type=UpdateType.CLOSURE.value,
      start_date=start_date,
      end_date=end_date )

   assert create_input is None
