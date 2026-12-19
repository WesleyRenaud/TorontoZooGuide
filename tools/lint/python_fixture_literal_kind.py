from __future__ import annotations

import ast
import re


class PythonFixtureLiteralKind():
   FIXTURE_CLOCK_RE = re.compile( r'^\d{1,2}:\d{2}(?: [AP]M)?$' )
   FIXTURE_DATE_RE = re.compile( r'^\d{4}-\d{2}-\d{2}$' )
   FIXTURE_SQL_RE = re.compile(
      r'\b(?:SELECT|INSERT|UPDATE|DELETE|FROM|VALUES)\b',
      re.IGNORECASE )


   @classmethod
   def is_type_expression( cls, value: str ) -> bool:
      try:
         tree = ast.parse( value.strip(), mode='eval' )
      except SyntaxError:
         return False

      if not isinstance( tree.body, ( ast.Name, ast.Attribute, ast.Subscript, ast.BinOp ) ):
         return False

      for node in ast.walk( tree ):
         if not isinstance( node, (
               ast.Expression,
               ast.Name,
               ast.Attribute,
               ast.Subscript,
               ast.Tuple,
               ast.List,
               ast.Load,
               ast.BinOp,
               ast.BitOr,
               ast.Constant ) ):
            return False

         if isinstance( node, ast.BinOp ) and not isinstance( node.op, ast.BitOr ):
            return False

         if (
               isinstance( node, ast.Constant )
               and node.value is not None
               and node.value is not Ellipsis
               and not isinstance( node.value, ( str, int, bool ) ) ):
            return False

      return True


   @classmethod
   def fixture_literal_kind( cls, value: str ) -> str | None:
      if cls.FIXTURE_CLOCK_RE.fullmatch( value ):
         return 'clock'

      if cls.FIXTURE_DATE_RE.fullmatch( value ):
         return 'date'

      if '\n' in value or cls.FIXTURE_SQL_RE.search( value ):
         return None

      if cls.is_type_expression( value ):
         return None

      words = re.findall( r'[A-Za-z0-9]+', value )

      if ' ' not in value or not words or max( len( word ) for word in words ) < 2:
         return None

      if not any( character.isalpha() for character in value ):
         return None

      return 'phrase'
