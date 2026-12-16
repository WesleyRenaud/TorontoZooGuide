from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.domain.itinerary_transportation_marker_coords_builder import ItineraryTransportationMarkerCoordsBuilder
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.transportation.data_access.transportation_station_record import TransportationStationRecord


MAIN_STATION = TransportationStationRecord(
   name=TestPlaces.transportation.MAIN_ZOOMOBILE_STATION,
   description='Main',
   x_coord=10.0,
   y_coord=20.0,
)

ATTRACTION_COORDS = ( 30.0, 40.0 )


def _leg() -> ItineraryTransportationLeg:
   return ItineraryTransportationLeg(
      from_station=MAIN_STATION.name,
      to_station=TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION,
      start_time=DateValues.display_time_string( time( 11, 0 ) ),
      end_time=DateValues.display_time_string( time( 11, 20 ) ),
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction=False )


def Test_Build_TestWithLegs_ExpectMainStationCoords() -> None:
   legs = [ _leg() ]

   coords = ItineraryTransportationMarkerCoordsBuilder.build(
      legs,
      ATTRACTION_COORDS,
      MAIN_STATION )

   assert coords == ( MAIN_STATION.x_coord, MAIN_STATION.y_coord )


def Test_Build_TestNoLegsAndNoAttractionCoords_ExpectMainStationCoords() -> None:
   attraction_coords = None

   coords = ItineraryTransportationMarkerCoordsBuilder.build(
      [],
      attraction_coords,
      MAIN_STATION )

   assert coords == ( MAIN_STATION.x_coord, MAIN_STATION.y_coord )


def Test_Build_TestNoLegsWithAttractionCoords_ExpectAttractionCoords() -> None:
   coords = ItineraryTransportationMarkerCoordsBuilder.build(
      [],
      ATTRACTION_COORDS,
      MAIN_STATION )

   assert coords == ATTRACTION_COORDS
