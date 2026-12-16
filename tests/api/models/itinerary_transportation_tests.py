from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.itinerary_transportation import ItineraryTransportation
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.models.itinerary_transportation_station import ItineraryTransportationStation
from api.shared.date_values import DateValues
from api.shared.enums.itinerary_transportation_station_role import ItineraryTransportationStationRole
from api.shared.value_conversion import ValueConversion

TIME_11_30_AM = DateValues.display_time_string( time( 11, 30 ) )

def Test_ToDict_TestZoomobile_ExpectSerializedFields() -> None:
   transportation = ItineraryTransportation(
      name=TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction=True,
      old_likelihood=1,
      likelihood=3,
      start_time=DateValues.display_time_string( time( 11, 0 ) ),
      end_time=TIME_11_30_AM,
      legs=[
         ItineraryTransportationLeg(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            added_as_attraction=False,
            from_station='Main',
            to_station='Canada',
            start_time=TIME_11_30_AM,
            end_time=DateValues.display_time_string( time( 11, 45 ) ) ),
      ],
      stations=[
         ItineraryTransportationStation(
            name='Main',
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            role=ItineraryTransportationStationRole.ONBOARDING,
            description='Main station',
            x_coord=1.0,
            y_coord=2.0 ),
      ],
      route='route-a',
      bulk_transit_evaluated=True )

   result = transportation.to_dict()

   assert result[ 'name' ] == transportation.name
   assert result[ 'added_as_attraction' ] is ValueConversion.as_boolean(
      transportation.added_as_attraction )
   assert result[ 'bulk_transit_evaluated' ] is ValueConversion.as_boolean(
      transportation.bulk_transit_evaluated )
   assert result[ 'legs' ] == [ leg.to_dict() for leg in transportation.legs ]
   assert result[ 'stations' ] == [
      station.to_dict() for station in transportation.stations ]
