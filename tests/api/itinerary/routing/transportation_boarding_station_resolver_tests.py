from __future__ import annotations

from datetime import time

from api.itinerary.routing.transit_ride_endpoint import TransitRideEndpoint
from api.itinerary.routing.transportation_boarding_station_resolver import TransportationBoardingStationResolver
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName

TIME_10_20_AM = DateValues.display_time_string( time( 10, 20 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )

MAIN_STATION = 'Main Zoomobile Station'
CANADA_STATION = 'Canadian Domain Zoomobile Station'
AFRICA_STATION = 'Africa Zoomobile Station'
EURASIA_STATION = 'Eurasia Zoomobile Station'
TRANSPORTATION_LEGS = [
   ItineraryTransportationLeg(
      MAIN_STATION,
      CANADA_STATION,
      DateValues.display_time_string( time( 10, 0 ) ),
      TIME_10_20_AM,
      TransportationName.ZOOMOBILE,
      False ),
   ItineraryTransportationLeg(
      CANADA_STATION,
      AFRICA_STATION,
      TIME_10_20_AM,
      TIME_10_30_AM,
      TransportationName.ZOOMOBILE,
      False ),
   ItineraryTransportationLeg(
      'Tundra Zoomobile Station',
      EURASIA_STATION,
      TIME_10_30_AM,
      DateValues.display_time_string( time( 10, 45 ) ),
      TransportationName.ZOOMOBILE,
      False ),
]


def Test_StationForLegs_TestOnboardingEndpoint_ExpectFirstFromStation() -> None:
   station = TransportationBoardingStationResolver.station_for_legs(
      TRANSPORTATION_LEGS,
      TransitRideEndpoint.ONBOARDING )

   assert station == TRANSPORTATION_LEGS[ Position.FIRST ].from_station


def Test_StationForLegs_TestOffboardingEndpoint_ExpectLastToStation() -> None:
   station = TransportationBoardingStationResolver.station_for_legs(
      TRANSPORTATION_LEGS,
      TransitRideEndpoint.OFFBOARDING )

   assert station == TRANSPORTATION_LEGS[ Position.LAST ].to_station
