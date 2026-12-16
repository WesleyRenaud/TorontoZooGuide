from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.models.restaurant import Restaurant
from api.restaurants.search.restaurants_matching_query_builder import RestaurantsMatchingQueryBuilder


def Test_Build_TestMatchingQuery_ExpectMatchingRestaurantOnly() -> None:
   africa_restaurant = Restaurant(
      name=TestPlaces.restaurants.AFRICA_RESTAURANT,
      location='Africa',
      sub_location=None )
   beavertails = Restaurant(
      name='Beavertails',
      location=TestPlaces.exhibits.TUNDRA_TREK,
      sub_location=None )
   restaurants = [ africa_restaurant, beavertails ]
   query = 'africa'

   matches = RestaurantsMatchingQueryBuilder.build( restaurants, query )

   assert [ restaurant.name for restaurant in matches ] == [ africa_restaurant.name ]
