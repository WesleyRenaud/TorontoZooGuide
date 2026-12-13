from __future__ import annotations

from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.shared.enums.transportation_name import TransportationName


LION_TALK = 'African Lion'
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
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      transportation_rows=transportation_rows )

   names = saved.transportation_names()

   assert names == [
      row.transportation for row in transportation_rows
   ]
