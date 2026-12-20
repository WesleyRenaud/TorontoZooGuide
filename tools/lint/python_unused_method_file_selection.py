from __future__ import annotations

import ast
from pathlib import Path

from tools.lint.project_root import ProjectRoot


class PythonUnusedMethodFileSelection():
   ROOT = ProjectRoot.find()
   EXCLUDED_PARTS = { '.git', '.venv', '__pycache__', 'node_modules', 'tests' }


   @classmethod
   def iter_production_files( cls ) -> list[ Path ]:
      return sorted(
         path
         for path in cls.ROOT.rglob( '*.py' )
         if not cls.EXCLUDED_PARTS & set( path.relative_to( cls.ROOT ).parts ) )


   @classmethod
   def parse_production_trees( cls ) -> dict[ Path, ast.Module ]:
      return {
         path: ast.parse( path.read_text( encoding='utf-8' ) )
         for path in cls.iter_production_files()
      }
