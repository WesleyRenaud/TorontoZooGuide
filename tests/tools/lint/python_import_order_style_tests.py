from __future__ import annotations

import ast

from tools.lint.import_block_line_range import ImportBlockLineRange
from tools.lint.import_declaration import ImportDeclaration
from tools.lint.import_sort_key import ImportSortKey
from tools.lint.python_import_order_style import PythonImportOrderStyle

STDLIB_IMPORT_SOURCE = 'import os'
PLAIN_ALIAS_SOURCE = STDLIB_IMPORT_SOURCE
NAMED_ALIAS_SOURCE = 'import os as operating_system'
STAR_IMPORT_SOURCE = 'from os import *'
UNSORTED_ALIASES_SOURCE = 'from os import path, name'
FROM_IMPORT_SOURCE = 'from os.path import join'
RELATIVE_IMPORT_SOURCE = 'from .other import thing'
BARE_RELATIVE_IMPORT_SOURCE = 'from . import thing'
FUTURE_IMPORT_SOURCE = 'from __future__ import annotations'
THIRD_PARTY_IMPORT_SOURCE = 'import pytest'
PROJECT_IMPORT_SOURCE = 'from api.zoo import Zoo'
CONFTEST_IMPORT_SOURCE = 'from conftest import thing'
GROUPED_SOURCE = 'import pytest\nimport os\nfrom api.zoo import Zoo'
MULTILINE_SOURCE = 'x = 1\n\nfrom os import (\n   path,\n)\n'
PLAIN_ALIAS = 'os'
NAMED_ALIAS = 'os as operating_system'
OS_MODULE = 'os'
OS_PATH_MODULE = 'os.path'
RELATIVE_MODULE = '.other'
BARE_RELATIVE_MODULE = '.'
FUTURE_GROUP = '0-future'
STDLIB_GROUP = '1-stdlib'
THIRD_PARTY_GROUP = '2-third-party'
PROJECT_GROUP = '3-project'
EXPECTED_GROUPED_BLOCK = 'import os\n\nimport pytest\n\nfrom api.zoo import Zoo'
MULTILINE_FIRST_LINE = 3
MULTILINE_LAST_LINE = 5


def _alias( source: str ) -> ast.alias:
   node = ast.parse( source ).body[ 0 ]
   assert isinstance( node, ( ast.Import, ast.ImportFrom ) )
   return node.names[ 0 ]


def _aliases( source: str ) -> list[ ast.alias ]:
   node = ast.parse( source ).body[ 0 ]
   assert isinstance( node, ( ast.Import, ast.ImportFrom ) )
   return node.names


def _import( source: str ) -> ast.Import | ast.ImportFrom:
   node = ast.parse( source ).body[ 0 ]
   assert isinstance( node, ( ast.Import, ast.ImportFrom ) )
   return node


def _imports( source: str ) -> list[ ast.Import | ast.ImportFrom ]:
   nodes: list[ ast.Import | ast.ImportFrom ] = []

   for node in ast.parse( source ).body:
      if isinstance( node, ( ast.Import, ast.ImportFrom ) ):
         nodes.append( node )

   return nodes


def Test_FormatAlias_TestPlainAlias_ExpectName() -> None:
   result = PythonImportOrderStyle.format_alias( _alias( PLAIN_ALIAS_SOURCE ) )

   assert result == PLAIN_ALIAS


def Test_FormatAlias_TestNamedAlias_ExpectNameAndAlias() -> None:
   result = PythonImportOrderStyle.format_alias( _alias( NAMED_ALIAS_SOURCE ) )

   assert result == NAMED_ALIAS


def Test_SortedAliases_TestUnsortedAliases_ExpectSortedAliases() -> None:
   result = PythonImportOrderStyle.sorted_aliases( _aliases( UNSORTED_ALIASES_SOURCE ) )

   assert [ alias.name for alias in result ] == [ 'name', 'path' ]


def Test_SortedAliases_TestStarImport_ExpectOriginalOrder() -> None:
   aliases = _aliases( STAR_IMPORT_SOURCE )

   result = PythonImportOrderStyle.sorted_aliases( aliases )

   assert result == aliases


def Test_GetImportModule_TestPlainImport_ExpectModuleName() -> None:
   result = PythonImportOrderStyle.get_import_module( _import( STDLIB_IMPORT_SOURCE ) )

   assert result == OS_MODULE


def Test_GetImportModule_TestFromImport_ExpectModuleName() -> None:
   result = PythonImportOrderStyle.get_import_module( _import( FROM_IMPORT_SOURCE ) )

   assert result == OS_PATH_MODULE


def Test_GetImportModule_TestRelativeImport_ExpectDottedModule() -> None:
   result = PythonImportOrderStyle.get_import_module( _import( RELATIVE_IMPORT_SOURCE ) )

   assert result == RELATIVE_MODULE


def Test_GetImportModule_TestBareRelativeImport_ExpectDot() -> None:
   result = PythonImportOrderStyle.get_import_module( _import( BARE_RELATIVE_IMPORT_SOURCE ) )

   assert result == BARE_RELATIVE_MODULE


def Test_GetImportRoot_TestDottedModule_ExpectFirstPart() -> None:
   result = PythonImportOrderStyle.get_import_root( OS_PATH_MODULE )

   assert result == OS_MODULE


def Test_GetImportRoot_TestRelativeModule_ExpectEmptyRoot() -> None:
   result = PythonImportOrderStyle.get_import_root( RELATIVE_MODULE )

   assert result == ''


def Test_ClassifyImportGroup_TestFutureImport_ExpectFutureGroup() -> None:
   result = PythonImportOrderStyle.classify_import_group( _import( FUTURE_IMPORT_SOURCE ) )

   assert result == FUTURE_GROUP


def Test_ClassifyImportGroup_TestStdlibImport_ExpectStdlibGroup() -> None:
   result = PythonImportOrderStyle.classify_import_group( _import( STDLIB_IMPORT_SOURCE ) )

   assert result == STDLIB_GROUP


def Test_ClassifyImportGroup_TestThirdPartyImport_ExpectThirdPartyGroup() -> None:
   result = PythonImportOrderStyle.classify_import_group( _import( THIRD_PARTY_IMPORT_SOURCE ) )

   assert result == THIRD_PARTY_GROUP


def Test_ClassifyImportGroup_TestProjectImport_ExpectProjectGroup() -> None:
   result = PythonImportOrderStyle.classify_import_group( _import( PROJECT_IMPORT_SOURCE ) )

   assert result == PROJECT_GROUP


def Test_ClassifyImportGroup_TestConftestImport_ExpectProjectGroup() -> None:
   result = PythonImportOrderStyle.classify_import_group( _import( CONFTEST_IMPORT_SOURCE ) )

   assert result == PROJECT_GROUP


def Test_ClassifyImportGroup_TestRelativeImport_ExpectProjectGroup() -> None:
   result = PythonImportOrderStyle.classify_import_group( _import( RELATIVE_IMPORT_SOURCE ) )

   assert result == PROJECT_GROUP


def Test_FormatImportNode_TestPlainImport_ExpectImportStatement() -> None:
   result = PythonImportOrderStyle.format_import_node( _import( STDLIB_IMPORT_SOURCE ) )

   assert result == STDLIB_IMPORT_SOURCE


def Test_FormatImportNode_TestNamedAlias_ExpectAliasStatement() -> None:
   result = PythonImportOrderStyle.format_import_node( _import( NAMED_ALIAS_SOURCE ) )

   assert result == NAMED_ALIAS_SOURCE


def Test_FormatImportNode_TestUnsortedAliases_ExpectSortedStatement() -> None:
   result = PythonImportOrderStyle.format_import_node( _import( UNSORTED_ALIASES_SOURCE ) )

   assert result == 'from os import name, path'


def Test_FormatImportNode_TestRelativeImport_ExpectRelativeStatement() -> None:
   result = PythonImportOrderStyle.format_import_node( _import( RELATIVE_IMPORT_SOURCE ) )

   assert result == RELATIVE_IMPORT_SOURCE


def Test_GetImportSortKey_TestFromImport_ExpectModuleAndAlias() -> None:
   result = PythonImportOrderStyle.get_import_sort_key( _import( FROM_IMPORT_SOURCE ) )

   assert result == ImportSortKey( OS_PATH_MODULE, 'join' )


def Test_GetImportSortKey_TestRelativeImport_ExpectModuleWithoutDots() -> None:
   result = PythonImportOrderStyle.get_import_sort_key( _import( RELATIVE_IMPORT_SOURCE ) )

   assert result == ImportSortKey( 'other', 'thing' )


def Test_BuildImportDeclaration_TestProjectImport_ExpectDeclaration() -> None:
   result = PythonImportOrderStyle.build_import_declaration( _import( PROJECT_IMPORT_SOURCE ) )

   assert result == ImportDeclaration(
      group=PROJECT_GROUP,
      sort_key=ImportSortKey( 'api.zoo', 'zoo' ),
      text=PROJECT_IMPORT_SOURCE )


def Test_BuildExpectedImportBlock_TestMixedGroups_ExpectGroupedBlock() -> None:
   result = PythonImportOrderStyle.build_expected_import_block( _imports( GROUPED_SOURCE ) )

   assert result == EXPECTED_GROUPED_BLOCK


def Test_GetImportBlockLineRange_TestMultilineImport_ExpectFirstAndLastLine() -> None:
   result = PythonImportOrderStyle.get_import_block_line_range( _imports( MULTILINE_SOURCE ) )

   assert result == ImportBlockLineRange( MULTILINE_FIRST_LINE, MULTILINE_LAST_LINE )
