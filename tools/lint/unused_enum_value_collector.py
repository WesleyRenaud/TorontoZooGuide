from __future__ import annotations

import ast
import json
from pathlib import Path
import re

from tools.lint.enum_value_definition import EnumValueDefinition
from tools.lint.project_root import ProjectRoot


class UnusedEnumValueCollector():
   ROOT = ProjectRoot.find()
   EXCLUDED_PARTS = { '.git', '.venv', '__pycache__', 'node_modules', 'tests' }
   ENUM_BASES = { 'Enum', 'IntEnum', 'StrEnum' }
   CATALOG_PATH = Path( 'shared/enums/catalog.json' )
   STRING_CATALOG_PREFIX = 'scripts/strings/'
   SHARED_ENUM_PREFIX = 'shared/enums/'
   PRODUCTION_SUFFIXES = { '.py', '.js', '.mjs', '.html', '.json', '.svg' }
   PRODUCTION_DIRS = ( 'api', 'pages', 'scripts', 'shared', 'tools' )
   _cached_root: Path | None = None
   _cached_files: dict[ str, str ] | None = None


   @classmethod
   def is_production_file( cls, path: Path ) -> bool:
      if cls.EXCLUDED_PARTS & set( path.relative_to( cls.ROOT ).parts ):
         return False

      return path.suffix in cls.PRODUCTION_SUFFIXES


   @classmethod
   def iter_production_files( cls ) -> list[ Path ]:
      paths: list[ Path ] = []

      for directory in cls.PRODUCTION_DIRS:
         root = cls.ROOT / directory

         if not root.exists():
            continue

         paths.extend(
            path
            for path in root.rglob( '*' )
            if path.is_file() and cls.is_production_file( path ) )

      return sorted( paths )


   @classmethod
   def production_texts( cls ) -> dict[ str, str ]:
      if cls._cached_files is not None and cls._cached_root == cls.ROOT:
         return cls._cached_files

      cls._cached_root = cls.ROOT
      cls._cached_files = {
         cls.relative_path( path ): path.read_text( encoding='utf-8' )
         for path in cls.iter_production_files()
      }
      return cls._cached_files


   @classmethod
   def relative_path( cls, path: Path ) -> str:
      return path.relative_to( cls.ROOT ).as_posix()


   @classmethod
   def is_definition_path( cls, relative_path: str ) -> bool:
      return (
         relative_path.startswith( cls.SHARED_ENUM_PREFIX )
         or relative_path.startswith( cls.STRING_CATALOG_PREFIX )
         or relative_path == 'scripts/strings.js' )


   @classmethod
   def usage_text( cls, excluded_paths: set[ str ] ) -> str:
      return '\n'.join(
         text
         for relative_path, text in cls.production_texts().items()
         if relative_path not in excluded_paths
         and not cls.is_definition_path( relative_path ) )


   @classmethod
   def base_name( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Name ):
         return node.id

      if isinstance( node, ast.Attribute ):
         return node.attr

      return None


   @classmethod
   def class_is_walked( cls, class_names: list[ str ], text: str ) -> bool:
      for class_name in class_names:
         patterns = (
            rf'\bfor\s+\w+\s+in\s+{ class_name }\b',
            rf'\b{ class_name }\s*\(',
            rf'\b{ class_name }\.VALUES\b',
            rf'\b{ class_name }\.__members__\b',
         )

         if any( re.search( pattern, text ) for pattern in patterns ):
            return True

      return False


   @classmethod
   def name_is_used( cls, name: str, text: str ) -> bool:
      return re.search( rf'\b{ re.escape( name ) }\b', text ) is not None


   @classmethod
   def value_is_used( cls, value: str, text: str ) -> bool:
      if value == '':
         return False

      return re.search(
         rf'(?<![A-Za-z0-9_]){ re.escape( value ) }(?![A-Za-z0-9_])',
         text ) is not None


   @classmethod
   def definition_file_usage( cls, definition: EnumValueDefinition ) -> str:
      relative_path = cls.relative_path( definition.path )
      lines = cls.production_texts().get( relative_path, '' ).splitlines()

      return '\n'.join(
         line
         for index, line in enumerate( lines, start=1 )
         if index != definition.line )


   @classmethod
   def member_is_used(
         cls,
         definition: EnumValueDefinition,
         text: str ) -> bool:
      checked_text = text + '\n' + cls.definition_file_usage( definition )

      if cls.class_is_walked( definition.class_names, checked_text ):
         return True

      if cls.name_is_used( definition.name, checked_text ):
         return True

      return cls.value_is_used( definition.value, checked_text )


   @classmethod
   def json_line( cls, path: Path, name: str ) -> int:
      needle = f'"{ name }"'

      for index, line in enumerate( path.read_text( encoding='utf-8' ).splitlines(), start=1 ):
         if needle in line:
            return index

      return 1


   @classmethod
   def wire_value( cls, value: str | int | dict[ str, object ] ) -> str:
      if isinstance( value, dict ):
         return str( value[ 'kind' ] )

      return str( value )


   @classmethod
   def shared_definitions( cls ) -> list[ EnumValueDefinition ]:
      catalog_path = cls.ROOT / cls.CATALOG_PATH
      catalog = json.loads( catalog_path.read_text( encoding='utf-8' ) )
      definitions: list[ EnumValueDefinition ] = []

      for entry in catalog[ 'enums' ]:
         json_path = cls.ROOT / 'shared' / 'enums' / entry[ 'json' ]
         members = json.loads( json_path.read_text( encoding='utf-8' ) )
         class_names = [ entry[ 'pythonClass' ] ]

         if 'javascriptClass' in entry:
            class_names.append( entry[ 'javascriptClass' ] )

         for name, value in members.items():
            definitions.append( EnumValueDefinition(
               json_path,
               cls.json_line( json_path, name ),
               name,
               cls.wire_value( value ),
               class_names ) )

      return definitions


   @classmethod
   def shared_python_classes( cls ) -> set[ str ]:
      catalog = json.loads(
         ( cls.ROOT / cls.CATALOG_PATH ).read_text( encoding='utf-8' ) )

      return {
         entry[ 'pythonClass' ]
         for entry in catalog[ 'enums' ]
      }


   @classmethod
   def python_class_definitions( cls ) -> list[ EnumValueDefinition ]:
      shared_classes = cls.shared_python_classes()
      definitions: list[ EnumValueDefinition ] = []

      for relative_path, text in cls.production_texts().items():
         if not relative_path.endswith( '.py' ):
            continue

         path = cls.ROOT / relative_path
         tree = ast.parse( text )

         for node in ast.walk( tree ):
            if not isinstance( node, ast.ClassDef ):
               continue

            if node.name in shared_classes:
               continue

            if not any( cls.base_name( base ) in cls.ENUM_BASES for base in node.bases ):
               continue

            for item in node.body:
               if not isinstance( item, ast.Assign ) or len( item.targets ) != 1:
                  continue

               target = item.targets[ 0 ]

               if not isinstance( target, ast.Name ) or target.id.startswith( '_' ):
                  continue

               value = ''

               if isinstance( item.value, ast.Constant ):
                  value = str( item.value.value )

               definitions.append( EnumValueDefinition(
                  path,
                  item.lineno,
                  target.id,
                  value,
                  [ node.name ] ) )

      return definitions


   @classmethod
   def collect( cls ) -> list[ EnumValueDefinition ]:
      return cls.shared_definitions() + cls.python_class_definitions()
