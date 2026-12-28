from __future__ import annotations

import json

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.attractions.coordinators.attraction_coordinator import AttractionCoordinator
from api.event_sites.coordinators.event_site_coordinator import EventSiteCoordinator
from api.events.coordinators.event_coordinator import EventCoordinator
from api.exhibits.coordinators.exhibit_coordinator import ExhibitCoordinator
from api.giftshops.coordinators.gift_shop_coordinator import GiftShopCoordinator
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.guest_services.coordinators.guest_service_coordinator import GuestServiceCoordinator
from api.pavilions.coordinators.pavilion_coordinator import PavilionCoordinator
from api.request_connection_provider import RequestConnectionProvider
from api.restaurants.coordinators.restaurant_coordinator import RestaurantCoordinator
from api.transportation.coordinators.transportation_coordinator import TransportationCoordinator
from api.updates.data_access.update_provider import UpdateProvider
from api.wild_encounters.coordinators.wild_encounter_coordinator import WildEncounterCoordinator


class ImageCatalogue():
   UPDATE_HISTORY_START = '0001-01-01'


   @classmethod
   def guardians_talks( cls ) -> list[ dict[ str, str ] ]:
      talks: list[ dict[ str, str ] ] = []

      for location in GuardiansCoordinator.get_guardians_talk_locations():
         for talk in GuardiansCoordinator.get_guardians_talk_names_at_location( location ):
            talks.append( {
               'location': location,
               'name': talk.name,
            } )

      return talks


   @classmethod
   def records( cls ) -> dict[ str, object ]:
      with RequestConnectionProvider.connect():
         return {
            'regions': [
               region.name
               for region in ExhibitCoordinator.get_regions()
            ],
            'exhibits': ExhibitCoordinator.get_exhibits(),
            'animals': [
               {
                  'exhibit': animal.exhibit,
                  'species': animal.species,
               }
               for animal in AnimalCoordinator.get_animal_species_exhibits()
            ],
            'attractions': AttractionCoordinator.get_attraction_names(),
            'restaurants': RestaurantCoordinator.get_restaurant_names(),
            'gift-shops': GiftShopCoordinator.get_gift_shop_names(),
            'pavilions': [
               pavilion.name
               for pavilion in PavilionCoordinator.get_pavilions()
            ],
            'wild-encounters': WildEncounterCoordinator.get_wild_encounter_names(),
            'transportation-stations': TransportationCoordinator.get_transportation_station_names(),
            'transportations': TransportationCoordinator.get_transportation_names(),
            'guardians-talks': cls.guardians_talks(),
            'guest-services': [
               service.service_type
               for service in GuestServiceCoordinator.get_guest_services()
            ],
            'event-sites': [
               site.name
               for site in EventSiteCoordinator.get_event_sites()
            ],
            'events': [
               event.name
               for event in EventCoordinator.get_events()
            ],
            'updates': [
               update.title
               for update in UpdateProvider.fetch_updates(
                  RequestConnectionProvider.get(),
                  cls.UPDATE_HISTORY_START )
            ],
         }


   @classmethod
   def main( cls ) -> int:
      print( json.dumps( cls.records() ) )
      return 0


if __name__ == '__main__':
   raise SystemExit( ImageCatalogue.main() )
