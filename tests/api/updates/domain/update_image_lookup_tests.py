from __future__ import annotations

from pathlib import Path

import pytest

from api.updates.domain.update_image_lookup import UpdateImageLookup
from tools.checks.asset_key_normalizer import AssetKeyNormalizer


IMAGE_TITLE = 'Puppe the Orangutan Passes Away'
NO_IMAGE_TITLE = 'New Baby Camel!'


def test_has_image_returns_true_when_image_file_exists(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   ( tmp_path / AssetKeyNormalizer.file_name( IMAGE_TITLE ) ).write_bytes( b'' )
   monkeypatch.setattr( UpdateImageLookup, 'FOLDER', tmp_path )

   assert UpdateImageLookup.has_image( IMAGE_TITLE ) is True


def test_has_image_returns_false_when_image_file_is_missing(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( UpdateImageLookup, 'FOLDER', tmp_path )

   assert UpdateImageLookup.has_image( NO_IMAGE_TITLE ) is False
