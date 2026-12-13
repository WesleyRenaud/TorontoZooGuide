from __future__ import annotations

from ...animals.search.species_exhibit_key_builder import SpeciesExhibitKeyBuilder
from ...animals.search.viewing_spot_key_builder import ViewingSpotKeyBuilder
from ..data_access.itinerary_status_provider import ItineraryStatusProvider
from ..data_access.saved_itinerary import SavedItinerary
from .itinerary_suppressed_warnings_builder import ItinerarySuppressedWarningsBuilder
from ..scheduling.items.listed_schedule_item_key import ListedScheduleItemKey
from ...shared.enums import ItineraryErrorType
from ...types import Types
from ...walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


class ScheduleItemNotOnItineraryWarningBuilder():
   @classmethod
   def saved_itinerary_has_schedule_item(
         cls,
         saved_itinerary: SavedItinerary,
         schedule_item_key: ListedScheduleItemKey.Key ) -> bool:
      if isinstance( schedule_item_key, ViewingSpotNameKey ):
         if schedule_item_key.enclosure_name != None:
            spot_key = ViewingSpotKeyBuilder.from_values(
               schedule_item_key.species,
               schedule_item_key.exhibit,
               schedule_item_key.enclosure_name )
            return any(
               row.viewing_spot_key() == spot_key
               for row in saved_itinerary.animal_rows
            )

         key = SpeciesExhibitKeyBuilder.from_values(
            schedule_item_key.species,
            schedule_item_key.exhibit )
         return key in saved_itinerary.species_exhibit_pairs()

      return (
         schedule_item_key.name in saved_itinerary.attraction_names()
         or schedule_item_key.name in saved_itinerary.transportation_names()
      )


   @classmethod
   def is_required(
         cls,
         conn: Types.Connection,
         saved_itinerary: SavedItinerary,
         schedule_item_key: ListedScheduleItemKey.Key,
         *,
         confirming_schedule_item_not_on_itinerary: bool,
         suppressed_warnings: list[ ItineraryErrorType ] | None = None ) -> bool:
      if confirming_schedule_item_not_on_itinerary:
         return False

      if ItineraryStatusProvider.is_itinerary_error_suppressed(
            conn,
            ItineraryErrorType.ITEM_NOT_ON_ITINERARY ):
         if suppressed_warnings is not None:
            ItinerarySuppressedWarningsBuilder.append_suppressed_warning(
               suppressed_warnings,
               ItineraryErrorType.ITEM_NOT_ON_ITINERARY )

         return False

      return not cls.saved_itinerary_has_schedule_item(
         saved_itinerary,
         schedule_item_key )
