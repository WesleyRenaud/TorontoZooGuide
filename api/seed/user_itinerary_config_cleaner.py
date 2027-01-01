from __future__ import annotations

from ..app_string_provider import AppStringProvider
from ..database_connection_provider import DatabaseConnectionProvider
from ..itinerary.data_access.itinerary_status_provider import ItineraryStatusProvider
from ..types import Types


class UserItineraryConfigCleaner():
   @classmethod
   def clear( cls, cursor: Types.Cursor ) -> None:
      ItineraryStatusProvider.clear_itinerary_status_suppressions( cursor )


   @classmethod
   def main( cls, db_path: str = 'animals.db' ) -> None:
      conn = DatabaseConnectionProvider.open( db_path )
      cursor = conn.cursor()

      try:
         suppressed_before = ItineraryStatusProvider.fetch_suppressed_status_values( conn )
         cls.clear( cursor )
         conn.commit()
      finally:
         cursor.close()
         DatabaseConnectionProvider.close( conn )

      if suppressed_before:
         print( AppStringProvider.format(
            'common.userItinerarySuppressionsCleared',
            values=', '.join( suppressed_before ) ) )
      else:
         print( AppStringProvider.format( 'common.userItinerarySuppressionsNone' ) )

      print( AppStringProvider.format( 'common.userItineraryConfigCleared' ) )


if __name__ == '__main__':
   UserItineraryConfigCleaner.main()
