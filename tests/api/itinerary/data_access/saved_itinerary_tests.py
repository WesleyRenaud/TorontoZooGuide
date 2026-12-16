from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.shared.date_values import DateValues
from api.shared.enums.transportation_name import TransportationName


LION_TALK = TestPlaces.animals.AFRICAN_LION
RHINO_ENCOUNTER = 'White Rhinoceros'


def Test_TransportationNames_TestTransportationRows_ExpectNames() -> None:
   transportation = TransportationName.ZOOMOBILE
   transportation_rows = [
      ItineraryTransportationRecord(
         transportation=transportation,
         old_likelihood=None,
         new_likelihood=3,
         added_as_attraction=False ),
   ]
   saved = SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 6, 15 ) ),
      arrival_time=DateValues.display_time_string( time( 9, 30 ) ),
      departure_time=DateValues.display_time_string( time( 17, 0 ) ),
      transportation_rows=transportation_rows )

   names = saved.transportation_names()

   assert names == [
      row.transportation for row in transportation_rows
   ]
