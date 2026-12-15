from __future__ import annotations

import ast
from datetime import date
from fnmatch import fnmatch
import keyword
from pathlib import Path
import re
import sys
import tomllib
from typing import Any
import unicodedata

from api.app_string_provider import AppStringProvider
from tools.lint.fixture_literal_plan import FixtureLiteralPlan
from tools.lint.production_prefix import ProductionPrefix
from tools.lint.project_root import ProjectRoot
from tools.lint.source_edit import SourceEdit
from tools.lint.source_span import SourceSpan


class PythonUnitTestStyle():
   FULL_TEST_NAME_RE = re.compile( AppStringProvider.values()[ 'lint.fullTestName' ] )
   PARAMETRIZED_TEST_NAME_RE = re.compile( AppStringProvider.values()[ 'lint.shortTestName' ] )
   PRODUCTION_PREFIXES = (
      ( 'tests/api/', 'api' ),
      ( 'tests/tools/checks/', 'tools/checks' ),
      ( 'tests/tools/', 'tools' ),
   )
   ROOT = ProjectRoot.find()
   FIXTURE_CLOCK_RE = re.compile( r'^\d{1,2}:\d{2}(?: [AP]M)?$' )
   DISPLAY_CLOCK_RE = re.compile(
      r'(?<!\d)(?:0?[1-9]|1[0-2]):[0-5]\d(?::[0-5]\d)? [AP]M\b' )
   DISPLAY_CLOCK_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   DISPLAY_DATE_RE = re.compile(
      r'(?<![A-Za-z])(?:January|February|March|April|May|June|July|August|'
      r'September|October|November|December) \d{1,2}, \d{4}' )
   DISPLAY_DATE_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   DATE_KEY_RE = re.compile( r'(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)' )
   DATE_KEY_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   TIME_KEY_RE = re.compile(
      r'(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?![:\d]| ?[AaPp][Mm])' )
   TIME_KEY_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   FIXTURE_DATE_RE = re.compile( r'^\d{4}-\d{2}-\d{2}$' )
   FIXTURE_SQL_RE = re.compile(
      r'\b(?:SELECT|INSERT|UPDATE|DELETE|FROM|VALUES)\b',
      re.IGNORECASE )
   SHOULD_FIX = '--fix' in sys.argv


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      try:
         return path.relative_to( cls.ROOT ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def load_config( cls ) -> dict[ str, Any ]:
      pyproject_path = cls.ROOT / 'pyproject.toml'

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( 'tzg_python_unit_tests', {} )
      )


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      display_path = cls.get_display_path( path )

      if any( part in { '.git', '__pycache__', 'node_modules' } for part in path.parts ):
         return True

      for pattern in patterns:
         if fnmatch( display_path, pattern ):
            return True

      return False


   @classmethod
   def production_prefix( cls, test_path: Path ) -> ProductionPrefix | None:
      display_path = cls.get_display_path( test_path )

      for test_prefix, production in cls.PRODUCTION_PREFIXES:
         if display_path.startswith( test_prefix ):
            return ProductionPrefix( test_prefix, production )

      return None


   @classmethod
   def expected_production_file( cls, test_path: Path ) -> Path:
      test_prefix, production = cls.production_prefix( test_path )
      stem = test_path.name[ : -len( '_tests.py' ) ]
      relative_parent = test_path.relative_to( cls.ROOT / test_prefix ).parent

      return cls.ROOT / production / relative_parent / f'{ stem }.py'


   @classmethod
   def has_parametrize_decorator( cls, node: ast.FunctionDef ) -> bool:
      for decorator in node.decorator_list:
         if isinstance( decorator, ast.Attribute ) and decorator.attr == 'parametrize':
            return True

         if (
               isinstance( decorator, ast.Call )
               and isinstance( decorator.func, ast.Attribute )
               and decorator.func.attr == 'parametrize' ):
            return True

      return False


   @classmethod
   def has_fixture_decorator( cls, node: ast.FunctionDef ) -> bool:
      for decorator in node.decorator_list:
         if isinstance( decorator, ast.Attribute ) and decorator.attr == 'fixture':
            return True

         if (
               isinstance( decorator, ast.Call )
               and isinstance( decorator.func, ast.Attribute )
               and decorator.func.attr == 'fixture' ):
            return True

      return False


   @classmethod
   def is_test_setup_definition( cls, node: ast.AST ) -> bool:
      if isinstance( node, ast.FunctionDef ):
         if node.name.startswith( 'Test_' ):
            return False

         if node.name.startswith( '_' ):
            return True

         return cls.has_fixture_decorator( node )

      if isinstance( node, ( ast.ClassDef, ast.Assign, ast.AnnAssign ) ):
         return True

      return False


   @classmethod
   def check_test_file_names( cls, test_paths: list[ Path ] ) -> list[ str ]:
      violations: list[ str ] = []
      production_to_tests: dict[ str, list[ str ] ] = {}

      for test_path in test_paths:
         display_path = cls.get_display_path( test_path )

         if cls.production_prefix( test_path ) == None:
            continue

         if test_path.name in ( 'conftest.py', '__init__.py' ):
            continue

         if not test_path.name.endswith( '_tests.py' ):
            violations.append( AppStringProvider.format(
               'lint.messages.testsMustEndWithTestsPy',
               path=display_path ) )
            continue

         production_file = cls.expected_production_file( test_path )
         production_display_path = cls.get_display_path( production_file )

         if not production_file.exists():
            violations.append( AppStringProvider.format(
               'lint.messages.expectedProductionFile',
               path=display_path,
               productionPath=production_display_path ) )
            continue

         production_to_tests.setdefault(
            production_display_path,
            [] ).append( display_path )

      for production_display_path, test_display_paths in production_to_tests.items():
         if len( test_display_paths ) > 1:
            violations.append( AppStringProvider.format(
               'lint.messages.multipleTestFiles',
               path=production_display_path,
               tests=', '.join( sorted( test_display_paths ) ) ) )

      return violations


   @classmethod
   def check_test_function_names( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
      violations: list[ str ] = []

      for node in tree.body:
         if not isinstance( node, ast.FunctionDef ) or not node.name.startswith( 'Test_' ):
            continue

         if cls.FULL_TEST_NAME_RE.match( node.name ):
            continue

         if (
               cls.has_parametrize_decorator( node )
               and cls.PARAMETRIZED_TEST_NAME_RE.match( node.name ) ):
            continue

         violations.append( AppStringProvider.format(
            'lint.messages.pythonTestName',
            path=display_path,
            line=node.lineno,
            name=node.name ) )

      return violations


   @classmethod
   def test_definition_start_line( cls, node: ast.FunctionDef ) -> int:
      if node.decorator_list:
         return min( decorator.lineno for decorator in node.decorator_list )

      return node.lineno


   @classmethod
   def check_test_spacing( cls, test_path: Path, file_text: str, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
      lines = file_text.splitlines()
      tests = [
         node
         for node in tree.body
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( 'Test_' )
      ]
      violations: list[ str ] = []

      for _previous, current in zip( tests, tests[ 1: ] ):
         current_start = cls.test_definition_start_line( current )
         blank_line_count = 0
         line_index = current_start - 2

         while line_index >= 0 and lines[ line_index ].strip() == '':
            blank_line_count += 1
            line_index -= 1

         if blank_line_count == 2:
            continue

         violations.append( AppStringProvider.format(
            'lint.messages.blankLinesBetweenTests',
            path=display_path,
            line=current_start,
            count=blank_line_count ) )

      return violations


   @classmethod
   def check_helper_grouping( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
      violations: list[ str ] = []
      seen_test = False

      for node in tree.body:
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( 'Test_' ):
            seen_test = True
            continue

         if not seen_test:
            continue

         if isinstance( node, ast.FunctionDef ) and cls.is_test_setup_definition( node ):
            kind = 'fixture' if cls.has_fixture_decorator( node ) else 'helper'

            violations.append( AppStringProvider.format(
               'lint.messages.helperBeforeTests',
               path=display_path,
               line=node.lineno,
               kind=kind,
               name=node.name ) )

      return violations


   @classmethod
   def check_test_syntax(
         cls,
         test_path: Path,
         tree: ast.AST,
         *,
         check_nested_definitions: bool ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
      violations = [
         AppStringProvider.format(
            'lint.messages.noTryBlocks',
            path=display_path,
            line=node.lineno )
         for node in ast.walk( tree )
         if isinstance( node, ( ast.Try, ast.TryStar ) )
      ]

      if not check_nested_definitions:
         return violations

      def visit( node: ast.AST, test_name: str ) -> None:
         for child in ast.iter_child_nodes( node ):
            if isinstance( child, ast.ClassDef ):
               violations.append( AppStringProvider.format(
                  'lint.messages.noNestedClass',
                  path=display_path,
                  line=child.lineno,
                  name=child.name,
                  testName=test_name ) )

               for member in child.body:
                  if isinstance( member, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
                     violations.append( AppStringProvider.format(
                        'lint.messages.noNestedMethod',
                        path=display_path,
                        line=member.lineno,
                        name=member.name,
                        testName=test_name ) )

            visit( child, test_name )

      for node in tree.body:
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( 'Test_' ):
            visit( node, node.name )

      return violations


   @classmethod
   def fixture_literal_kind( cls, value: str ) -> str | None:
      if cls.FIXTURE_CLOCK_RE.fullmatch( value ):
         return 'clock'

      if cls.FIXTURE_DATE_RE.fullmatch( value ):
         return 'date'

      if '\n' in value or cls.FIXTURE_SQL_RE.search( value ):
         return None

      words = re.findall( r'[A-Za-z0-9]+', value )

      if ' ' not in value or not words or max( len( word ) for word in words ) < 2:
         return None

      if not any( character.isalpha() for character in value ):
         return None

      return 'phrase'


   @classmethod
   def docstring_constant_ids( cls, tree: ast.AST ) -> set[ int ]:
      constants: set[ int ] = set()

      def consider( body: list[ ast.stmt ] ) -> None:
         if not body:
            return

         statement = body[ 0 ]

         if (
               isinstance( statement, ast.Expr )
               and isinstance( statement.value, ast.Constant )
               and isinstance( statement.value.value, str ) ):
            constants.add( id( statement.value ) )

      if isinstance( tree, ast.Module ):
         consider( tree.body )

      for node in ast.walk( tree ):
         if isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef ) ):
            consider( node.body )

      return constants


   @classmethod
   def fixture_literals( cls, tree: ast.AST ) -> list[ ast.Constant ]:
      skipped = cls.docstring_constant_ids( tree )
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
   def check_display_clocks( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )

      if display_path in cls.DISPLAY_CLOCK_ORACLES:
         return []

      skipped = cls.docstring_constant_ids( tree )
      violations: list[ str ] = []

      for node in ast.walk( tree ):
         if (
               not isinstance( node, ast.Constant )
               or not isinstance( node.value, str )
               or id( node ) in skipped ):
            continue

         for match in cls.DISPLAY_CLOCK_RE.finditer( node.value ):
            line = node.lineno + node.value.count( '\n', 0, match.start() )
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenDisplayClock',
               path=display_path,
               line=line,
               value=repr( match.group( 0 ) ),
               helper='DateValues.display_time_string' ) )

      return violations


   @classmethod
   def check_display_dates( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )

      if display_path in cls.DISPLAY_DATE_ORACLES:
         return []

      skipped = cls.docstring_constant_ids( tree )
      violations: list[ str ] = []

      for node in ast.walk( tree ):
         if (
               not isinstance( node, ast.Constant )
               or not isinstance( node.value, str )
               or id( node ) in skipped ):
            continue

         for match in cls.DISPLAY_DATE_RE.finditer( node.value ):
            line = node.lineno + node.value.count( '\n', 0, match.start() )
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenDisplayDate',
               path=display_path,
               line=line,
               value=repr( match.group( 0 ) ),
               helper='DateValues.display_date_string' ) )

      return violations


   @classmethod
   def date_key_is_real( cls, text: str ) -> bool:
      year_text, month_text, day_text = text.split( '-' )

      try:
         value = date( int( year_text ), int( month_text ), int( day_text ) )
      except ValueError:
         return False

      return value.isoformat() == text


   @classmethod
   def check_date_keys( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )

      if display_path in cls.DATE_KEY_ORACLES:
         return []

      skipped = cls.docstring_constant_ids( tree )
      violations: list[ str ] = []

      for node in ast.walk( tree ):
         if (
               not isinstance( node, ast.Constant )
               or not isinstance( node.value, str )
               or id( node ) in skipped ):
            continue

         for match in cls.DATE_KEY_RE.finditer( node.value ):
            key = match.group( 0 )

            if not cls.date_key_is_real( key ):
               continue

            line = node.lineno + node.value.count( '\n', 0, match.start() )
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenDateKey',
               path=display_path,
               line=line,
               value=repr( key ),
               helper='DateValues.date_key_string' ) )

      return violations


   @classmethod
   def check_time_keys( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )

      if display_path in cls.TIME_KEY_ORACLES:
         return []

      skipped = cls.docstring_constant_ids( tree )
      violations: list[ str ] = []

      for node in ast.walk( tree ):
         if (
               not isinstance( node, ast.Constant )
               or not isinstance( node.value, str )
               or id( node ) in skipped ):
            continue

         for match in cls.TIME_KEY_RE.finditer( node.value ):
            line = node.lineno + node.value.count( '\n', 0, match.start() )
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenTimeKey',
               path=display_path,
               line=line,
               value=repr( match.group( 0 ) ),
               helper='DateValues.time_key_string' ) )

      return violations


   @classmethod
   def check_repeated_fixture_literals( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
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
         block = '\n'.join( sorted( inserted, key=lambda line: line.split()[ 0 ] ) ) + '\n'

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


   @classmethod
   def iter_test_files( cls, include: list[ str ] ) -> list[ Path ]:
      paths: set[ Path ] = set()

      for pattern in include:
         paths.update( cls.ROOT.glob( pattern ) )

      return sorted( paths )


   @classmethod
   def main( cls ) -> int:
      config = cls.load_config()
      include = config.get( 'include', [ 'tests/api/**/*.py' ] )
      exclude = config.get( 'exclude', [ 'tests/api/api_test_support/**' ] )
      test_paths = [
         path
         for path in cls.iter_test_files( include )
         if not cls.is_excluded_path( path, exclude )
      ]

      if cls.SHOULD_FIX:
         for path in test_paths:
            cls.fix_repeated_fixture_literals( path )

      violations: list[ str ] = []
      violations.extend( cls.check_test_file_names( test_paths ) )
      syntax_paths = list( dict.fromkeys( [
         *test_paths,
         *cls.iter_test_files( [ 'tests/**/*.py' ] ),
      ] ) )
      file_texts: dict[ Path, str ] = {}
      trees: dict[ Path, ast.AST ] = {}

      for path in syntax_paths:
         display_path = cls.get_display_path( path )

         try:
            file_text = path.read_text()
            file_texts[ path ] = file_text
            trees[ path ] = ast.parse( file_text )
         except SyntaxError as error:
            violations.append( AppStringProvider.format(
               'lint.messages.syntaxError',
               path=display_path,
               error=error ) )

      for path in test_paths:
         tree = trees.get( path )

         if tree == None:
            continue

         violations.extend( cls.check_display_clocks( path, tree ) )
         violations.extend( cls.check_display_dates( path, tree ) )
         violations.extend( cls.check_date_keys( path, tree ) )
         violations.extend( cls.check_time_keys( path, tree ) )
         violations.extend( cls.check_repeated_fixture_literals( path, tree ) )
         violations.extend( cls.check_test_function_names( path, tree ) )
         violations.extend( cls.check_test_spacing( path, file_texts[ path ], tree ) )
         violations.extend( cls.check_helper_grouping( path, tree ) )

      named_test_paths = set( test_paths )

      for path in cls.iter_test_files( [ 'tests/**/*.py' ] ):
         tree = trees.get( path )

         if tree == None:
            continue

         violations.extend( cls.check_test_syntax(
            path,
            tree,
            check_nested_definitions=path in named_test_paths ) )

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundUnitTestViolations',
         count=len( violations ) ) )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonUnitTestStyle.main() )
