from __future__ import annotations

import ast
from pathlib import Path

from api.shared.text_values import TextValues
from tools.lint.fixture_literal_plan import FixtureLiteralPlan
from tools.lint.python_fixture_literal_collector import PythonFixtureLiteralCollector
from tools.lint.python_fixture_literal_source import PythonFixtureLiteralSource
from tools.lint.python_repeated_fixture_plan import PythonRepeatedFixturePlan
from tools.lint.source_edit import SourceEdit


class PythonRepeatedFixtureLiteralFixer():
   @classmethod
   def fix_repeated_fixture_literals( cls, test_path: Path ) -> None:
      source = test_path.read_text()

      try:
         tree = ast.parse( source )
      except SyntaxError:
         return

      updated = cls.fixed_source( source, tree )

      if updated != source:
         test_path.write_text( updated )


   @classmethod
   def fixed_source( cls, source: str, tree: ast.Module ) -> str:
      plan = PythonRepeatedFixturePlan.repeated_fixture_plan( tree )

      if not plan:
         return source

      grouped = PythonFixtureLiteralCollector.group_fixture_literals( tree )
      edits = cls.literal_edits( source, tree, grouped, plan )
      inserted = cls.inserted_definitions( source, tree, grouped, plan )

      if not edits and not inserted:
         return source

      edits.sort()

      if cls.edits_overlap( edits ):
         return source

      updated = cls.apply_edits( source, edits )

      if not inserted:
         return updated

      return cls.insert_definitions( updated, source, tree, edits, inserted )


   @classmethod
   def literal_edits(
         cls,
         source: str,
         tree: ast.Module,
         grouped: dict[ str, list[ ast.Constant ] ],
         plan: dict[ str, FixtureLiteralPlan ] ) -> list[ SourceEdit ]:
      starts = PythonFixtureLiteralSource.line_starts( source )
      edits: list[ SourceEdit ] = []

      for value, nodes in grouped.items():
         if value not in plan:
            continue

         entry = plan[ value ]

         if cls.keeper_moves( tree, entry, nodes ):
            span = PythonFixtureLiteralSource.statement_span( starts, entry.keeper, len( source ) )
            edits.append( SourceEdit( span.start, span.end, '' ) )

         for node in nodes:
            if entry.node is not None and node is entry.node:
               continue

            edits.append( cls.replacement_edit( source, starts, node, entry.name ) )

      return edits


   @classmethod
   def replacement_edit(
         cls,
         source: str,
         starts: list[ int ],
         node: ast.Constant,
         name: str ) -> SourceEdit:
      end_line = node.end_lineno or node.lineno
      end_column = node.end_col_offset or node.col_offset
      start = PythonFixtureLiteralSource.source_position( source, starts, node.lineno, node.col_offset )
      end = PythonFixtureLiteralSource.source_position( source, starts, end_line, end_column )
      return SourceEdit( start, end, name )


   @classmethod
   def keeper_moves(
         cls,
         tree: ast.Module,
         entry: FixtureLiteralPlan,
         nodes: list[ ast.Constant ] ) -> bool:
      if entry.keeper is None or entry.node is None:
         return False

      return PythonRepeatedFixturePlan.keeper_must_move( entry.keeper, nodes, tree )


   @classmethod
   def inserted_definitions(
         cls,
         source: str,
         tree: ast.Module,
         grouped: dict[ str, list[ ast.Constant ] ],
         plan: dict[ str, FixtureLiteralPlan ] ) -> list[ str ]:
      starts = PythonFixtureLiteralSource.line_starts( source )
      inserted: list[ str ] = []

      for value, nodes in grouped.items():
         if value not in plan:
            continue

         entry = plan[ value ]

         if entry.keeper is None:
            inserted.append( f'{ entry.name } = { PythonFixtureLiteralSource.quote_literal( value ) }' )
         elif cls.keeper_moves( tree, entry, nodes ):
            span = PythonFixtureLiteralSource.statement_span( starts, entry.keeper, len( source ) )
            inserted.append( source[ span.start:span.end ].strip( '\n' ) )

      return inserted


   @classmethod
   def edits_overlap( cls, edits: list[ SourceEdit ] ) -> bool:
      return any(
         previous.end > current.start
         for previous, current in zip( edits, edits[ 1: ] ) )


   @classmethod
   def apply_edits( cls, source: str, edits: list[ SourceEdit ] ) -> str:
      updated = source

      for edit in reversed( edits ):
         updated = updated[ :edit.start ] + edit.text + updated[ edit.end: ]

      return updated


   @classmethod
   def insert_definitions(
         cls,
         updated: str,
         source: str,
         tree: ast.Module,
         edits: list[ SourceEdit ],
         inserted: list[ str ] ) -> str:
      starts = PythonFixtureLiteralSource.line_starts( source )
      insert_at = PythonFixtureLiteralSource.insert_offset( tree, starts, source )
      insert_at += cls.shift_before( edits, insert_at )
      block = cls.definition_block( updated, insert_at, inserted )
      return updated[ :insert_at ] + block + updated[ insert_at: ]


   @classmethod
   def shift_before( cls, edits: list[ SourceEdit ], insert_at: int ) -> int:
      delta = 0

      for edit in edits:
         if edit.start >= insert_at:
            break

         delta += len( edit.text ) - ( edit.end - edit.start )

      return delta


   @classmethod
   def definition_block(
         cls,
         updated: str,
         insert_at: int,
         inserted: list[ str ] ) -> str:
      block = TextValues.join_lines( sorted( inserted, key=lambda line: line.split()[ 0 ] ) ) + '\n'

      if (
            insert_at > 0
            and updated[ insert_at - 1 ] == '\n'
            and updated[ insert_at - 2:insert_at ] != '\n\n' ):
         block = '\n' + block

      if insert_at < len( updated ) and updated[ insert_at ] != '\n':
         block += '\n'

      return block
