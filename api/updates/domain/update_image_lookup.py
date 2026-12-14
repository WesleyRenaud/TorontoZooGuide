from __future__ import annotations

from tools.checks.asset_key_normalizer import AssetKeyNormalizer
from tools.checks.paths import Paths


class UpdateImageLookup():
   FOLDER = Paths.DETAIL_IMAGES / 'updates'


   @classmethod
   def has_image( cls, title: str ) -> bool:
      return ( cls.FOLDER / AssetKeyNormalizer.file_name( title ) ).is_file()
