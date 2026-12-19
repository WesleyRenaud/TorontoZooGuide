from __future__ import annotations

import ast
import keyword
from pathlib import Path
import re
import unicodedata

from api.app_string_provider import AppStringProvider
from api.shared.text_values import TextValues
from tools.lint.fixture_literal_plan import FixtureLiteralPlan
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_docstring_constants import PythonDocstringConstants
from tools.lint.source_edit import SourceEdit
from tools.lint.source_span import SourceSpan


class PythonRepeatedFixtureLiteralStyle():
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


   @classmethod
   def fixture_literals( cls, tree: ast.AST ) -> list[ ast.Constant ]:
      skipped = PythonDocstringConstants.docstring_constant_ids( tree )
      literals: list[ ast.Constant ] = []

      def visit( node: ast.AST, in_joined_string: bool ) -> None:
         if isinstance( node, ast.JoinedStr ):
            in_joined_string = True

         if (
               not in_joined_string
               and isinstance( node, ast.Constant )
               and isinstance( node.value, str )
               and id( node ) not in skipped
               and cls.fixture_literal_kind( node.value ) is not None ):
            literals.append( node )

         for child in ast.iter_child_nodes( node ):
            visit( child, in_joined_string )

      visit( tree, False )
      literals.sort( key=lambda node: ( node.lineno, node.col_offset ) )
      return literals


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

         if len( base ) > 50:
            base = base[ :50 ].rstrip( '_' )

         if not base or base[ 0 ].isdigit():
            base = f'TEXT_{ base }'.rstrip( '_' )

      name = base
      suffix = 2

      while name in taken or keyword.iskeyword( name ) or not name.isidentifier():
         name = f'{ base }_{ suffix }'
         suffix += 1

      taken.add( name )
      return name


   @classmethod
   def repeated_fixture_plan(
         cls,
         tree: ast.Module,
      ) -> dict[ str, FixtureLiteralPlan ]:
      grouped: dict[ str, list[ ast.Constant ] ] = {}

      for node in cls.fixture_literals( tree ):
         grouped.setdefault( node.value, [] ).append( node )

      assignments = cls.simple_string_assignments( tree )
      taken = cls.bound_names( tree )
      plan: dict[ str, FixtureLiteralPlan ] = {}

      for value, nodes in grouped.items():
         if len( nodes ) < 2:
            continue

         keeper = next(
            (
               statement
               for statement in assignments
               if isinstance( statement.value, ast.Constant )
               and statement.value.value == value
            ),
            None )

         if keeper is not None and isinstance( keeper.value, ast.Constant ):
            plan[ value ] = FixtureLiteralPlan(
               cls.assignment_name( keeper ),
               keeper,
               keeper.value )
            continue

         kind = cls.fixture_literal_kind( value ) or 'phrase'
         plan[ value ] = FixtureLiteralPlan(
            cls.constant_name( kind, value, taken ),
            None,
            None )

      return plan


   @classmethod
   def first_definition_line( cls, tree: ast.Module ) -> int | None:
      lines = [
         statement.lineno
         for statement in tree.body
         if isinstance( statement, ( ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef ) )
      ]

      if not lines:
         return None

      return min( lines )


   @classmethod
   def executes_at_import( cls, node: ast.AST, tree: ast.Module ) -> bool:
      for statement in tree.body:
         if not isinstance( statement, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
            continue

         end_line = statement.end_lineno or statement.lineno

         if statement.lineno <= node.lineno <= end_line:
            return False

      return True


   @classmethod
   def keeper_must_move(
         cls,
         keeper: ast.Assign | ast.AnnAssign,
         nodes: list[ ast.Constant ],
         tree: ast.Module ) -> bool:
      first_definition = cls.first_definition_line( tree )

      if first_definition is not None and keeper.lineno >= first_definition:
         return True

      return any(
         node is not keeper.value
         and node.lineno < keeper.lineno
         and cls.executes_at_import( node, tree )
         for node in nodes
      )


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


   @classmethod
   def check_repeated_fixture_literals( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )
      grouped: dict[ str, list[ ast.Constant ] ] = {}

      for node in cls.fixture_literals( tree ):
         grouped.setdefault( node.value, [] ).append( node )

      plan = cls.repeated_fixture_plan( tree )
      violations: list[ str ] = []

      for value, nodes in grouped.items():
         if value not in plan:
            continue

         _name, keeper, keeper_node = plan[ value ]

         for node in nodes:
            if (
                  keeper_node is not None
                  and node is keeper_node
                  and keeper is not None
                  and not cls.keeper_must_move( keeper, nodes, tree ) ):
               continue

            violations.append( AppStringProvider.format(
               'lint.messages.repeatedFixtureLiteral',
               path=display_path,
               line=node.lineno,
               value=repr( node.value ) ) )

      return violations


   @classmethod
   def fix_repeated_fixture_literals( cls, test_path: Path ) -> None:
      source = test_path.read_text()

      try:
         tree = ast.parse( source )
      except SyntaxError:
         return

      grouped: dict[ str, list[ ast.Constant ] ] = {}

      for node in cls.fixture_literals( tree ):
         grouped.setdefault( node.value, [] ).append( node )

      plan = cls.repeated_fixture_plan( tree )

      if not plan:
         return

      starts = cls.line_starts( source )
      edits: list[ SourceEdit ] = []
      inserted: list[ str ] = []

      for value, nodes in grouped.items():
         if value not in plan:
            continue

         name, keeper, keeper_node = plan[ value ]
         move = (
            keeper is not None
            and keeper_node is not None
            and cls.keeper_must_move( keeper, nodes, tree ) )

         if keeper is None:
            inserted.append( f'{ name } = { cls.quote_literal( value ) }' )
         elif move:
            span = cls.statement_span( starts, keeper, len( source ) )
            inserted.append( source[ span.start:span.end ].strip( '\n' ) )
            edits.append( SourceEdit( span.start, span.end, '' ) )

         for node in nodes:
            if keeper_node is not None and node is keeper_node:
               continue

            end_line = node.end_lineno or node.lineno
            end_column = node.end_col_offset or node.col_offset
            start = cls.source_position( source, starts, node.lineno, node.col_offset )
            end = cls.source_position( source, starts, end_line, end_column )
            edits.append( SourceEdit( start, end, name ) )

      if not edits and not inserted:
         return

      edits.sort()

      for previous, current in zip( edits, edits[ 1: ] ):
         if previous.end > current.start:
            return

      updated = source

      for edit in reversed( edits ):
         updated = updated[ :edit.start ] + edit.text + updated[ edit.end: ]

      if inserted:
         insert_at = cls.insert_offset( tree, starts, source )
         delta = 0

         for edit in edits:
            if edit.start >= insert_at:
               break

            delta += len( edit.text ) - ( edit.end - edit.start )

         insert_at += delta
         block = TextValues.join_lines( sorted( inserted, key=lambda line: line.split()[ 0 ] ) ) + '\n'

         if (
               insert_at > 0
               and updated[ insert_at - 1 ] == '\n'
               and updated[ insert_at - 2:insert_at ] != '\n\n' ):
            block = '\n' + block

         if insert_at < len( updated ) and updated[ insert_at ] != '\n':
            block += '\n'

         updated = updated[ :insert_at ] + block + updated[ insert_at: ]

      if updated != source:
         test_path.write_text( updated )
