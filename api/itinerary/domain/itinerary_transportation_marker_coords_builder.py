from __future__ import annotations

from ...models.itinerary_transportation_leg import ItineraryTransportationLeg
from ...transportation.data_access.transportation_station_record import TransportationStationRecord
from .transportation_marker_coordinates import TransportationMarkerCoordinates


class ItineraryTransportationMarkerCoordsBuilder():
   @classmethod
   def build(
         cls,
         legs: list[ ItineraryTransportationLeg ],
         attraction_coords: TransportationMarkerCoordinates | None,
         main_station: TransportationStationRecord,
   ) -> TransportationMarkerCoordinates:
      if legs or attraction_coords is None:
         return TransportationMarkerCoordinates(
            main_station.x_coord,
            main_station.y_coord )

      return attraction_coords
