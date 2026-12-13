from __future__ import annotations

from ....attractions.scheduling.attraction_operating_hours_resolver import AttractionOperatingHoursResolver
from .bulk_schedule_walk_order_builder import BulkScheduleWalkOrderBuilder
from ..core.time_block import TimeBlock
from ...data_access.itinerary_animal_record import ItineraryAnimalRecord
from ...data_access.itinerary_provider import ItineraryProvider
from ...data_access.itinerary_transportation_provider import ItineraryTransportationProvider
from ...data_access.itinerary_transportation_record import ItineraryTransportationRecord
from ...data_access.saved_itinerary_schedule_item_row_finder import SavedItineraryScheduleItemRowFinder
from ...data_access.schedule_itinerary_item_provider import ScheduleItineraryItemProvider
from ...data_access.schedule_itinerary_transportation_provider import ScheduleItineraryTransportationProvider
from .planned_transit_ride import PlannedTransitRide
from .planned_transit_rides import PlannedTransitRides
from ...routing.transit_ride_endpoint import TransitRideEndpoint
from ...routing.transportation_boarding_station_resolver import TransportationBoardingStationResolver
from ...routing.walk_travel_time_calculator import WalkTravelTimeCalculator
from .scheduled_animal_anchor import ScheduledAnimalAnchor
from ....shared.calendar_dates import DateValues
from ....shared.constants import Constants
from ....shared.duration_values import DurationValues
from ....shared.enums.position import Position
from ....shared.operating_hours import OperatingHours
from .shifted_animal_schedule import ShiftedAnimalSchedule
from .timed_animal_span import TimedAnimalSpan
from .transit_timeline_start import TransitTimelineStart
from ....transportation.data_access.transportation_station_provider import TransportationStationProvider
from ...transportation.transportation_day_loop import TransportationDayLoop
from ...transportation.transportation_day_loop_fetcher import TransportationDayLoopFetcher
from ...transportation.transportation_day_loop_leg_selector import TransportationDayLoopLegSelector
from ...transportation.transportation_ride_segment import TransportationRideSegment
from ...transportation_schedule_item_key import TransportationScheduleItemKey
from ....types import Types
from ....walk_graph.data_access.walk_graph_provider import WalkGraphProvider
from ....walk_graph.domain.walk_graph import WalkGraph
from ....walk_graph.shortest_path import WalkGraphAdjacency
from ....walk_graph.shortest_path_calculator import ShortestPathCalculator
from ....walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver
from ....walk_graph.walk_graph_adjacency_builder import WalkGraphAdjacencyBuilder
from ....walk_graph.walk_node_snapper import WalkNodeSnapper


class TransportationTransitRideApplier():
   @classmethod
   def apply(
         cls,
         conn: Types.Connection,
         *,
         transit_rows: list[ ItineraryTransportationRecord ],
         scheduled_animals: list[ ItineraryAnimalRecord ],
         visit_date: Types.DateKey | None,
         schedule_anchor_seconds: int,
         zoo_operating_hours: OperatingHours | None = None ) -> None:
      if not transit_rows or not scheduled_animals or visit_date is None:
         return

      walk_graph = WalkGraphProvider.fetch()
      adjacency = WalkGraphAdjacencyBuilder.build( walk_graph )
      entrance_node_id = str( walk_graph[ 'entrance_node_id' ] )
      saved_itinerary = ItineraryProvider.fetch_saved_itinerary( conn )

      for transit_row in transit_rows:
         parsed_visit_date = DateValues.parse_date_value( visit_date )

         if parsed_visit_date is None:
            continue

         day_loop = TransportationDayLoopFetcher.fetch(
            conn,
            transportation=transit_row.transportation,
            target_date=parsed_visit_date )

         if day_loop is None:
            continue

         station_walk_nodes = cls._station_walk_node_ids(
            conn,
            transportation=transit_row.transportation,
            day_loop=day_loop,
            walk_graph=walk_graph )

         if not station_walk_nodes:
            continue

         animal_anchors = cls._animal_anchors(
            walk_graph,
            entrance_node_id,
            scheduled_animals )

         if not animal_anchors:
            continue

         timeline_start_seconds, start_node_id = cls._transit_timeline_start(
            SavedItineraryScheduleItemRowFinder.find_saved_itinerary_transportation_row(
               saved_itinerary,
               TransportationScheduleItemKey(
                  name=transit_row.transportation,
                  added_as_attraction=True ) ),
            schedule_anchor_seconds=schedule_anchor_seconds,
            station_walk_nodes=station_walk_nodes,
            entrance_node_id=entrance_node_id )

         rides_before_animals, return_ride = cls._plan_rides_for_anchors(
            day_loop=day_loop,
            station_walk_nodes=station_walk_nodes,
            start_node_id=start_node_id,
            entrance_node_id=entrance_node_id,
            animal_anchors=animal_anchors,
            walk_graph=walk_graph,
            adjacency=adjacency )

         operating_hours = (
            None
            if zoo_operating_hours is None
            else AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds(
               conn,
               transit_row.transportation,
               visit_date=parsed_visit_date,
               zoo_operating_hours=zoo_operating_hours )
         )

         cls._apply_timeline(
            conn,
            transit_row=transit_row,
            day_loop=day_loop,
            animal_anchors=animal_anchors,
            rides_before_animals=rides_before_animals,
            return_ride=return_ride,
            timeline_start_seconds=timeline_start_seconds,
            start_node_id=start_node_id,
            walk_graph=walk_graph,
            adjacency=adjacency,
            station_walk_nodes=station_walk_nodes,
            operating_hours=operating_hours )

         cur = conn.cursor()

         try:
            ItineraryTransportationProvider.set_itinerary_transportation_bulk_transit_evaluated(
               cur,
               transportation=transit_row.transportation,
               added_as_attraction=transit_row.added_as_attraction,
               bulk_transit_evaluated=True )
            conn.commit()
         finally:
            cur.close()


   @classmethod
   def _transit_timeline_start(
         cls,
         companion_attraction_row: ItineraryTransportationRecord | None,
         *,
         schedule_anchor_seconds: int,
         station_walk_nodes: dict[ str, str ],
         entrance_node_id: str,
   ) -> TransitTimelineStart:
      if companion_attraction_row is None:
         return TransitTimelineStart( schedule_anchor_seconds, entrance_node_id )

      end_seconds = DateValues.time_value_in_seconds( companion_attraction_row.end_time )
      timeline_start_seconds = (
         schedule_anchor_seconds
         if end_seconds is None
         else max( schedule_anchor_seconds, end_seconds ) )

      if not companion_attraction_row.legs:
         return TransitTimelineStart( timeline_start_seconds, entrance_node_id )

      alight_node_id = station_walk_nodes.get(
         TransportationBoardingStationResolver.station_for_legs(
            companion_attraction_row.legs,
            TransitRideEndpoint.OFFBOARDING ) )

      return TransitTimelineStart(
         timeline_start_seconds,
         alight_node_id or entrance_node_id )


   @classmethod
   def _station_walk_node_ids(
         cls,
         conn: Types.Connection,
         *,
         transportation: str,
         day_loop: TransportationDayLoop,
         walk_graph: WalkGraph ) -> dict[ str, str ]:
      route_stations = {
         day_loop.main_station,
         *( leg.from_station for leg in day_loop.legs ),
         *( leg.to_station for leg in day_loop.legs ),
      }
      station_nodes: dict[ str, str ] = {}

      for station in TransportationStationProvider.fetch_transportation_station_records(
            conn,
            transportation ):
         if station.name not in route_stations:
            continue

         walk_node_id, _ = WalkNodeSnapper.snap(
            station.x_coord,
            station.y_coord,
            walk_graph )
         station_nodes[ station.name ] = walk_node_id

      return station_nodes


   @classmethod
   def _animal_anchors(
         cls,
         walk_graph: WalkGraph,
         entrance_node_id: str,
         scheduled_animals: list[ ItineraryAnimalRecord ],
   ) -> list[ ScheduledAnimalAnchor ]:
      timed_animals: list[ TimedAnimalSpan ] = []

      for animal in scheduled_animals:
         start_seconds = DateValues.time_value_in_seconds( animal.start_time )
         end_seconds = DateValues.time_value_in_seconds( animal.end_time )

         if start_seconds is None or end_seconds is None:
            continue

         timed_animals.append( TimedAnimalSpan( start_seconds, end_seconds, animal ) )

      timed_animals.sort( key=lambda item: item[ Position.FIRST ] )
      anchors: list[ ScheduledAnimalAnchor ] = []

      for start_seconds, end_seconds, animal in timed_animals:
         walk_node_id = BulkScheduleWalkOrderBuilder.representative_walk_node_id(
            walk_graph,
            entrance_node_id,
            animal.species,
            animal.exhibit,
            animal.enclosure_name )

         if walk_node_id is None:
            walk_node_id = ViewingSpotWalkNodeIdResolver.resolve(
               animal.species,
               animal.exhibit,
               animal.enclosure_name )

         if walk_node_id is None:
            continue

         anchors.append(
            ScheduledAnimalAnchor(
               animal=animal,
               walk_node_id=str( walk_node_id ),
               duration_seconds=max( 0, end_seconds - start_seconds ) ) )

      return anchors


   @classmethod
   def _plan_rides_for_anchors(
         cls,
         *,
         day_loop: TransportationDayLoop,
         station_walk_nodes: dict[ str, str ],
         start_node_id: str,
         entrance_node_id: str,
         animal_anchors: list[ ScheduledAnimalAnchor ],
         walk_graph: WalkGraph,
         adjacency: WalkGraphAdjacency,
   ) -> PlannedTransitRides:
      rides_before_animals: list[ PlannedTransitRide | None ] = []
      current_node_id = start_node_id

      for anchor in animal_anchors:
         rides_before_animals.append(
            cls._best_saving_ride(
               day_loop=day_loop,
               station_walk_nodes=station_walk_nodes,
               from_node_id=current_node_id,
               to_node_id=anchor.walk_node_id,
               walk_graph=walk_graph,
               adjacency=adjacency ) )
         current_node_id = anchor.walk_node_id

      return_ride = cls._best_saving_ride(
         day_loop=day_loop,
         station_walk_nodes=station_walk_nodes,
         from_node_id=current_node_id,
         to_node_id=entrance_node_id,
         walk_graph=walk_graph,
         adjacency=adjacency )

      return PlannedTransitRides( rides_before_animals, return_ride )


   @classmethod
   def _best_saving_ride(
         cls,
         *,
         day_loop: TransportationDayLoop,
         station_walk_nodes: dict[ str, str ],
         from_node_id: str,
         to_node_id: str,
         walk_graph: WalkGraph,
         adjacency: WalkGraphAdjacency,
   ) -> PlannedTransitRide | None:
      direct_walk_px = ShortestPathCalculator.distance(
         walk_graph,
         from_node_id,
         to_node_id,
         adjacency=adjacency )

      if direct_walk_px is None or direct_walk_px <= 0:
         return None

      max_remaining_px = (
         Constants.TRANSPORTATION_WALK_SAVINGS_MAX_REMAINING_FRACTION * direct_walk_px )
      max_ride_minutes = (
         Constants.TRANSPORTATION_RIDE_MAX_WALK_DURATION_MULTIPLIER
         * WalkTravelTimeCalculator.minutes_from_length_px( direct_walk_px ) )
      best_ride: PlannedTransitRide | None = None

      for board_station, board_node_id in station_walk_nodes.items():
         walk_to_board = ShortestPathCalculator.distance(
            walk_graph,
            from_node_id,
            board_node_id,
            adjacency=adjacency )

         if walk_to_board is None:
            continue

         for alight_station, alight_node_id in station_walk_nodes.items():
            if board_station == alight_station:
               continue

            legs = TransportationDayLoopLegSelector.select(
               day_loop,
               board_station,
               alight_station )

            if not legs:
               continue

            ride_duration_minutes = sum( leg.duration_minutes for leg in legs )

            if ride_duration_minutes > max_ride_minutes:
               continue

            walk_from_alight = ShortestPathCalculator.distance(
               walk_graph,
               alight_node_id,
               to_node_id,
               adjacency=adjacency )

            if walk_from_alight is None:
               continue

            remaining_walk_px = walk_to_board + walk_from_alight

            if remaining_walk_px > max_remaining_px:
               continue

            if (
                  best_ride is None
                  or remaining_walk_px < best_ride.remaining_walk_px ):
               best_ride = PlannedTransitRide(
                  from_station=board_station,
                  to_station=alight_station,
                  legs=list( legs ),
                  remaining_walk_px=remaining_walk_px )

      return best_ride


   @classmethod
   def _walk_seconds_to_station(
         cls,
         *,
         walk_graph: WalkGraph,
         adjacency: WalkGraphAdjacency,
         station_walk_nodes: dict[ str, str ],
         from_node_id: str,
         station_name: str ) -> int:
      board_node_id = station_walk_nodes.get( station_name )

      if board_node_id is None:
         return 0

      return WalkTravelTimeCalculator.seconds_between_nodes(
         walk_graph,
         from_node_id,
         board_node_id,
         adjacency=adjacency )


   @classmethod
   def _ride_window_within_operating_hours(
         cls,
         ride_start: int,
         ride_duration: int,
         operating_hours: OperatingHours | None,
   ) -> TimeBlock | None:
      if operating_hours is None:
         return TimeBlock( ride_start, ride_start + ride_duration )

      adjusted_start = max( ride_start, operating_hours.open_seconds )
      adjusted_end = adjusted_start + ride_duration

      if adjusted_end > operating_hours.close_seconds:
         return None

      return TimeBlock( adjusted_start, adjusted_end )


   @classmethod
   def _apply_timeline(
         cls,
         conn: Types.Connection,
         *,
         transit_row: ItineraryTransportationRecord,
         day_loop: TransportationDayLoop,
         animal_anchors: list[ ScheduledAnimalAnchor ],
         rides_before_animals: list[ PlannedTransitRide | None ],
         return_ride: PlannedTransitRide | None,
         timeline_start_seconds: int,
         start_node_id: str,
         walk_graph: WalkGraph,
         adjacency: WalkGraphAdjacency,
         station_walk_nodes: dict[ str, str ],
         operating_hours: OperatingHours | None ) -> None:
      segments: list[ TransportationRideSegment ] = []
      animal_updates: list[ ShiftedAnimalSchedule ] = []
      shift_seconds = 0
      cursor_seconds = timeline_start_seconds
      current_node_id = start_node_id

      for ride, anchor in zip( rides_before_animals, animal_anchors ):
         original_start = DateValues.time_value_in_seconds( anchor.animal.start_time )
         original_end = DateValues.time_value_in_seconds( anchor.animal.end_time )

         if original_start is None or original_end is None:
            continue

         animal_start = original_start + shift_seconds
         animal_end = original_end + shift_seconds

         if ride is not None:
            ride_duration = DurationValues.minutes_to_seconds(
               sum( leg.duration_minutes for leg in ride.legs ) )
            proposed_ride_start = (
               cursor_seconds
               + cls._walk_seconds_to_station(
                  walk_graph=walk_graph,
                  adjacency=adjacency,
                  station_walk_nodes=station_walk_nodes,
                  from_node_id=current_node_id,
                  station_name=ride.from_station ) )
            ride_window = cls._ride_window_within_operating_hours(
               proposed_ride_start,
               ride_duration,
               operating_hours )

            if ride_window is not None:
               ride_start, ride_end = ride_window

               if ride_end > animal_start:
                  extra = ride_end - animal_start
                  shift_seconds += extra
                  animal_start += extra
                  animal_end += extra

               segments.append(
                  TransportationRideSegment(
                     DateValues.schedule_time_key_from_seconds( ride_start ),
                     list( ride.legs ),
                  ) )
               cursor_seconds = max( cursor_seconds, ride_end )
               current_node_id = (
                  station_walk_nodes.get( ride.to_station )
                  or current_node_id )

         animal_updates.append(
            ShiftedAnimalSchedule(
               anchor.animal,
               DateValues.schedule_time_key_from_seconds( animal_start ),
               DateValues.schedule_time_key_from_seconds( animal_end ),
            ) )
         cursor_seconds = max( cursor_seconds, animal_end )
         current_node_id = anchor.walk_node_id

      if return_ride is not None:
         return_ride_duration = DurationValues.minutes_to_seconds(
            sum( leg.duration_minutes for leg in return_ride.legs ) )
         proposed_return_start = (
            cursor_seconds
            + cls._walk_seconds_to_station(
               walk_graph=walk_graph,
               adjacency=adjacency,
               station_walk_nodes=station_walk_nodes,
               from_node_id=current_node_id,
               station_name=return_ride.from_station ) )
         return_window = cls._ride_window_within_operating_hours(
            proposed_return_start,
            return_ride_duration,
            operating_hours )

         if return_window is not None:
            return_start, _return_end = return_window
            segments.append(
               TransportationRideSegment(
                  DateValues.schedule_time_key_from_seconds( return_start ),
                  list( return_ride.legs ),
               ) )

      if not segments:
         return

      cur = conn.cursor()

      try:
         for animal, start_time, end_time in animal_updates:
            ScheduleItineraryItemProvider.update_itinerary_animal_schedule(
               cur,
               species=animal.species,
               exhibit=animal.exhibit,
               enclosure_name=animal.enclosure_name,
               start_time=start_time,
               end_time=end_time )

         ScheduleItineraryTransportationProvider.apply_itinerary_transportation_ride_segments(
            cur,
            name=transit_row.transportation,
            added_as_attraction=transit_row.added_as_attraction,
            route=day_loop.route,
            segments=segments )
         conn.commit()
      finally:
         cur.close()
