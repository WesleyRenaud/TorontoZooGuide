from __future__ import annotations

import ast
import keyword
import re
import unicodedata


class PythonFixtureConstantName():
   MAX_NAME_LENGTH = 50


   @classmethod
   def simple_string_assignments(
         cls,
         tree: ast.Module ) -> list[ ast.Assign | ast.AnnAssign ]:
      assignments: list[ ast.Assign | ast.AnnAssign ] = []

      for statement in tree.body:
         if (
               isinstance( statement, ast.Assign )
               and len( statement.targets ) == 1
               and isinstance( statement.targets[ 0 ], ast.Name )
               and isinstance( statement.value, ast.Constant )
               and isinstance( statement.value.value, str ) ):
            assignments.append( statement )
            continue

         if (
               isinstance( statement, ast.AnnAssign )
               and isinstance( statement.target, ast.Name )
               and statement.value is not None
               and isinstance( statement.value, ast.Constant )
               and isinstance( statement.value.value, str ) ):
            assignments.append( statement )

      return assignments


   @classmethod
   def assignment_name( cls, statement: ast.Assign | ast.AnnAssign ) -> str:
      if isinstance( statement, ast.Assign ):
         target = statement.targets[ 0 ]
      else:
         target = statement.target

      return target.id


   @classmethod
   def bound_names( cls, tree: ast.AST ) -> set[ str ]:
      names: set[ str ] = set()

      for node in ast.walk( tree ):
         if isinstance( node, ast.Name ) and isinstance( node.ctx, ast.Store ):
            names.add( node.id )

         if isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef ) ):
            names.add( node.name )

         if isinstance( node, ast.arg ):
            names.add( node.arg )

         if isinstance( node, ast.alias ):
            names.add( node.asname or node.name.split( '.' )[ 0 ] )

      return names


   @classmethod
   def constant_name( cls, kind: str, value: str, taken: set[ str ] ) -> str:
      if kind == 'clock':
         base = 'TIME_' + value.replace( ':', '_' ).replace( ' ', '_' )
      elif kind == 'date':
         base = 'DATE_' + value.replace( '-', '_' )
      else:
         folded = unicodedata.normalize( 'NFKD', value )
         ascii_value = ''.join(
            character
            for character in folded
            if not unicodedata.combining( character ) )
         words = re.findall( r'[A-Za-z0-9]+', ascii_value )
         base = '_'.join( words ).upper()

         if len( base ) > cls.MAX_NAME_LENGTH:
            base = base[ :cls.MAX_NAME_LENGTH ].rstrip( '_' )

         if not base or base[ 0 ].isdigit():
            base = f'TEXT_{ base }'.rstrip( '_' )

      name = base
      suffix = 2

      while name in taken or keyword.iskeyword( name ) or not name.isidentifier():
         name = f'{ base }_{ suffix }'
         suffix += 1

      taken.add( name )
      return name
