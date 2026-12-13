from __future__ import annotations

from ...models.itinerary_transportation_leg import ItineraryTransportationLeg
from ...shared.enums.position import Position
from .transit_ride_endpoint import TransitRideEndpoint


class TransportationBoardingStationResolver():
   @classmethod
   def station_for_legs(
         cls,
         legs: list[ ItineraryTransportationLeg ],
         endpoint: TransitRideEndpoint,
         ) -> str:
      if endpoint is TransitRideEndpoint.ONBOARDING:
         return legs[ Position.FIRST ].from_station

      return legs[ Position.LAST ].to_station
