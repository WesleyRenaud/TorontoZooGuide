from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path
import re
import sys


class CheckSharedEnums():
   ROOT = Path( __file__ ).resolve().parents[ 1 ]
   CATALOG_PATH = ROOT / 'shared' / 'enums' / 'catalog.json'


   @classmethod
   def ensure_root_on_path( cls ) -> None:
      if str( cls.ROOT ) not in sys.path:
         sys.path.insert( 0, str( cls.ROOT ) )


   @classmethod
   def format_message( cls, key: str, **params: str ) -> str:
      cls.ensure_root_on_path()
      provider = importlib.import_module( 'api.app_string_provider' )
      return provider.AppStringProvider.format( key, **params )


   @classmethod
   def load_catalog( cls ) -> dict:
      return json.loads( cls.CATALOG_PATH.read_text( encoding='utf-8' ) )


   @classmethod
   def load_json_members( cls, json_name: str ) -> dict[ str, str | int ]:
      path = cls.ROOT / 'shared' / 'enums' / json_name
      members = json.loads( path.read_text( encoding='utf-8' ) )

      if not isinstance( members, dict ) or not members:
         raise ValueError( cls.format_message(
            'lint.messages.sharedEnumEmptyObject',
            path=str( path ) ) )

      return dict( sorted( members.items() ) )


   @classmethod
   def python_module_name( cls, relative_path: str ) -> str:
      return relative_path.removesuffix( '.py' ).replace( '/', '.' )


   @classmethod
   def has_object_values( cls, entry: dict, members: dict ) -> bool:
      if entry.get( 'valueShape' ) == 'object':
         return True

      return all( isinstance( value, dict ) for value in members.values() )


   @classmethod
   def expected_wire_values( cls, members: dict, object_shape: bool ) -> dict:
      if not object_shape:
         return members

      return {
         name: value[ 'kind' ]
         for name, value in members.items()
      }


   @classmethod
   def check_python( cls, entry: dict, members: dict, object_shape: bool ) -> list[ str ]:
      violations: list[ str ] = []
      module = importlib.import_module( cls.python_module_name( entry[ 'pythonModule' ] ) )
      enum_cls = getattr( module, entry[ 'pythonClass' ], None )

      if enum_cls is None:
         return [
            cls.format_message(
               'lint.messages.sharedEnumMissingPythonClass',
               pythonModule=entry[ 'pythonModule' ],
               pythonClass=entry[ 'pythonClass' ] )
         ]

      actual = {
         name: member.value
         for name, member in enum_cls.__members__.items()
      }

      if actual != cls.expected_wire_values( members, object_shape ):
         violations.append(
            cls.format_message(
               'lint.messages.sharedEnumPythonMismatch',
               pythonModule=entry[ 'pythonModule' ],
               pythonClass=entry[ 'pythonClass' ],
               json=entry[ 'json' ] )
         )

      return violations


   @classmethod
   def check_javascript( cls, entry: dict ) -> list[ str ]:
      if 'javascriptModule' not in entry:
         return []

      violations: list[ str ] = []
      path = cls.ROOT / entry[ 'javascriptModule' ]
      relative = entry[ 'javascriptModule' ]

      if not path.exists():
         return [
            cls.format_message(
               'lint.messages.sharedEnumMissingJavascriptFile',
               relative=relative )
         ]

      source = path.read_text( encoding='utf-8' )
      json_name = entry[ 'json' ]
      import_pattern = re.compile(
         rf"from\s+['\"][^'\"]*{ re.escape( json_name ) }['\"]\s+with\s*\{{\s*type:\s*['\"]json['\"]\s*\}}"
      )

      if not import_pattern.search( source ):
         violations.append(
            cls.format_message(
               'lint.messages.sharedEnumMissingJsonImport',
               relative=relative,
               json=json_name )
         )

      if f'export class { entry[ "javascriptClass" ] }' not in source:
         violations.append(
            cls.format_message(
               'lint.messages.sharedEnumMissingExportClass',
               relative=relative,
               javascriptClass=entry[ 'javascriptClass' ] )
         )

      freeze_assign_pattern = re.compile(
         rf'{ re.escape( entry[ "javascriptClass" ] ) }\s*\[[^\]]+\]\s*=\s*Object\.freeze\('
      )

      if 'Object.assign(' not in source and not freeze_assign_pattern.search( source ):
         violations.append(
            cls.format_message(
               'lint.messages.sharedEnumMustObjectAssign',
               relative=relative )
         )

      return violations


   @classmethod
   def report( cls, violations: list[ str ] ) -> int:
      if not violations:
         return 0

      print( cls.format_message( 'lint.messages.sharedEnumFailedHeader' ) )

      for violation in violations:
         print( cls.format_message(
            'lint.messages.sharedEnumViolation',
            violation=violation ) )

      return 1


   @classmethod
   def check( cls ) -> int:
      catalog = cls.load_catalog()
      violations: list[ str ] = []

      for entry in catalog[ 'enums' ]:
         members = cls.load_json_members( entry[ 'json' ] )
         object_shape = cls.has_object_values( entry, members )
         violations.extend( cls.check_python( entry, members, object_shape ) )
         violations.extend( cls.check_javascript( entry ) )

      return cls.report( violations )


   @classmethod
   def main( cls ) -> int:
      parser = argparse.ArgumentParser(
         description=cls.format_message( 'lint.messages.sharedEnumDescription' )
      )
      parser.parse_args()
      return cls.check()


if __name__ == '__main__':
   raise SystemExit( CheckSharedEnums.main() )
