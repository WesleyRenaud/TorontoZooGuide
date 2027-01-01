from __future__ import annotations

from ..app_string_provider import AppStringProvider
from .seed_runner import SeedRunner


class SchemaApplier():
   @classmethod
   def main( cls, db_path: str = 'animals.db' ) -> None:
      SeedRunner.apply_schema( db_path )
      print( AppStringProvider.format( 'common.databaseSchemaApplied' ) )


if __name__ == '__main__':
   SchemaApplier.main()
