from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.models.transportation_diff import TransportationDiff
from api.shared.date_values import DateValues

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_20_AM = DateValues.display_time_string( time( 10, 20 ) )

def Test_ToDict_TestLegsAndFlags_ExpectFrontendShape() -> None:
   leg = ItineraryTransportationLeg(
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      from_station=TestPlaces.transportation.MAIN_ZOOMOBILE_STATION,
      to_station=TestPlaces.transportation.EURASIA_ZOOMOBILE_STATION,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_20_AM,
      added_as_attraction=False )
   diff = TransportationDiff(
      name=TestPlaces.transportation.ZOOMMOBILE,
      old_likelihood=90,
      new_likelihood=70,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_20_AM,
      legs=[ leg ],
      route='summer',
      route_marker_sequences=[ [ 'zm-s-001' ] ],
      added_as_attraction=True,
      bulk_transit_evaluated=True )

   result = diff.to_dict()

   assert result[ 'name' ] == diff.name
   assert result[ 'old_likelihood' ] == diff.old_likelihood
   assert result[ 'new_likelihood' ] == diff.new_likelihood
   assert result[ 'start_time' ] == diff.start_time
   assert result[ 'end_time' ] == diff.end_time
   assert result[ 'legs' ] == [ transportation_leg.to_dict() for transportation_leg in diff.legs ]
   assert result[ 'route' ] == diff.route
   assert result[ 'route_marker_sequences' ] == diff.route_marker_sequences
   assert result[ 'added_as_attraction' ] is diff.added_as_attraction
   assert result[ 'bulk_transit_evaluated' ] is diff.bulk_transit_evaluated
