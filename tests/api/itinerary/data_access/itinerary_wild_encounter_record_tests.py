from __future__ import annotations

from datetime import time

from api.itinerary.data_access.itinerary_name_key_builder import ItineraryNameKeyBuilder
from api.itinerary.data_access.itinerary_wild_encounter_record import ItineraryWildEncounterRecord
from api.shared.date_values import DateValues


def Test_NameKey_TestRecord_ExpectNormalizedName() -> None:
   wild_encounter = 'Kangaroo'
   start_time = DateValues.display_time_string( time( 13, 0 ) )
   duration_minutes = 45
   record = ItineraryWildEncounterRecord(
      wild_encounter=wild_encounter,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ),
      is_deleted=False )

   name_key = record.name_key()

   assert name_key == ItineraryNameKeyBuilder.build( record.wild_encounter )
