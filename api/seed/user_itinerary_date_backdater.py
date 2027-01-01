from __future__ import annotations

from datetime import date
from datetime import timedelta

from ..app_string_provider import AppStringProvider
from ..database_connection_provider import DatabaseConnectionProvider
from ..types import Types


class UserItineraryDateBackdater():
   @classmethod
   def backdate_to_yesterday( cls, cursor: Types.Cursor ) -> str | None:
      yesterday = ( date.today() - timedelta( days=1 ) ).isoformat()
      cursor.execute(
         """   UPDATE ItineraryDate
                  SET ITINERARY_DATE = ?
         """,
         ( yesterday, ) )

      if cursor.rowcount < 1:
         return None

      return yesterday


   @classmethod
   def main( cls, db_path: str = 'animals.db' ) -> None:
      conn = DatabaseConnectionProvider.open( db_path )
      cursor = conn.cursor()

      try:
         backdated_to = cls.backdate_to_yesterday( cursor )
         conn.commit()
      finally:
         cursor.close()
         DatabaseConnectionProvider.close( conn )

      if backdated_to is None:
         print( AppStringProvider.format( 'common.userItineraryDateMissing' ) )
         return

      print( AppStringProvider.format(
         'common.userItineraryDateBackdated',
         date=backdated_to ) )


if __name__ == '__main__':
   UserItineraryDateBackdater.main()
