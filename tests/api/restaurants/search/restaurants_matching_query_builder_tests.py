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


def Test_Build_TestAccentedAndPlainQueries_ExpectMatchingRestaurants() -> None:
   accented = Restaurant(
      name=r'Café',
      location=TestPlaces.exhibits.TUNDRA_TREK,
      sub_location=None )
   plain = Restaurant(
      name=r'Cafe Terrace',
      location=TestPlaces.exhibits.TUNDRA_TREK,
      sub_location=None )
   other = Restaurant(
      name=r'Beavertails',
      location=TestPlaces.exhibits.TUNDRA_TREK,
      sub_location=None )
   restaurants = [ accented, plain, other ]

   plain_matches = RestaurantsMatchingQueryBuilder.build( restaurants, r'cafe' )
   accented_matches = RestaurantsMatchingQueryBuilder.build( restaurants, r'Café' )

   assert [ restaurant.name for restaurant in plain_matches ] == [ accented.name, plain.name ]
   assert [ restaurant.name for restaurant in accented_matches ] == [ accented.name, plain.name ]
