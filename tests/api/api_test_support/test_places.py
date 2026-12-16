from __future__ import annotations

import json
from pathlib import Path


class TestPlaces():
   _DATA = json.loads(
      ( Path( __file__ ).resolve().parents[ 3 ] / 'shared' / 'testPlaces.json' )
      .read_text( encoding='utf-8' )
   )
   animals = type( 'Animals', (), _DATA[ 'animals' ] )
   attractions = type( 'Attractions', (), _DATA[ 'attractions' ] )
   encounters = type( 'Encounters', (), _DATA[ 'encounters' ] )
   enclosures = type( 'Enclosures', (), _DATA[ 'enclosures' ] )
   exhibits = type( 'Exhibits', (), _DATA[ 'exhibits' ] )
   gift_shops = type( 'GiftShops', (), _DATA[ 'giftShops' ] )
   restaurants = type( 'Restaurants', (), _DATA[ 'restaurants' ] )
   talks = type( 'Talks', (), _DATA[ 'talks' ] )
   transportation = type( 'Transportation', (), _DATA[ 'transportation' ] )
