from __future__ import annotations

from typing import NamedTuple

from .module_file_signature import ModuleFileSignature


class ModulePreloadCache( NamedTuple ):
   signatures: list[ ModuleFileSignature ]
   urls: list[ str ]
