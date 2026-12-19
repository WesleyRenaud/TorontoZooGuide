from __future__ import annotations

import ast

from tools.lint.source_span import SourceSpan


class PythonFixtureLiteralSource():
   @classmethod
   def line_starts( cls, source: str ) -> list[ int ]:
      starts = [ 0 ]

      for index, character in enumerate( source ):
         if character == '\n':
            starts.append( index + 1 )

      return starts


   @classmethod
   def source_position(
         cls,
         source: str,
         starts: list[ int ],
         line: int,
         column: int ) -> int:
      line_start = starts[ line - 1 ]
      next_start = starts[ line ] if line < len( starts ) else len( source )
      line_bytes = source[ line_start:next_start ].encode( 'utf-8' )
      character_column = len( line_bytes[ :column ].decode( 'utf-8' ) )
      return line_start + character_column


   @classmethod
   def statement_span(
         cls,
         starts: list[ int ],
         statement: ast.AST,
         source_length: int ) -> SourceSpan:
      start = starts[ statement.lineno - 1 ]
      end_line = statement.end_lineno or statement.lineno
      end = starts[ end_line ] if end_line < len( starts ) else source_length
      return SourceSpan( start, end )


   @classmethod
   def quote_literal( cls, value: str ) -> str:
      if "'" not in value and '\\' not in value:
         return f"'{ value }'"

      return repr( value )


   @classmethod
   def insert_offset( cls, tree: ast.Module, starts: list[ int ], source: str ) -> int:
      insert_at = 0

      for index, statement in enumerate( tree.body ):
         if (
               index == 0
               and isinstance( statement, ast.Expr )
               and isinstance( statement.value, ast.Constant )
               and isinstance( statement.value.value, str ) ):
            continue

         if isinstance( statement, ( ast.Import, ast.ImportFrom ) ):
            end_line = statement.end_lineno or statement.lineno
            insert_at = starts[ end_line ] if end_line < len( starts ) else len( source )
            continue

         break

      if insert_at < len( source ) and source[ insert_at ] == '\n':
         insert_at += 1

      return insert_at
