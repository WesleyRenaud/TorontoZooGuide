from __future__ import annotations

from pathlib import Path

from tools.lint.project_root import ProjectRoot
from tools.lint.python_class_file_name_style import PythonClassFileNameStyle


class PythonNamespaceHolderModules():
   ROOT = ProjectRoot.find()
   HOLDER_STEMS = { 'paths', 'types', 'constants', 'data' }
   ROUTES_SUFFIX = '_routes'


   @classmethod
   def namespace_holder_class_name( cls, path: Path ) -> str | None:
      stem = path.stem

      if stem in cls.HOLDER_STEMS:
         return PythonClassFileNameStyle.snake_to_pascal( stem )

      if stem.endswith( cls.ROUTES_SUFFIX ):
         return PythonClassFileNameStyle.snake_to_pascal( stem )

      return None


   @classmethod
   def build_namespace_holder_modules( cls, include: list[ str ] ) -> dict[ str, str ]:
      modules: dict[ str, str ] = {}

      for pattern in include:
         for path in cls.ROOT.glob( pattern ):
            class_name = cls.namespace_holder_class_name( path )

            if class_name == None:
               continue

            modules[ path.stem ] = class_name

      return modules
