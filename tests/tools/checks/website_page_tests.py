from __future__ import annotations

from pathlib import Path
from subprocess import CompletedProcess

import pytest

from api.app_string_provider import AppStringProvider
from tools.checks.check_exit_code import CheckExitCode
from tools.checks.website_page import WebsitePage


def Test_Read_TestGonePage_ExpectStatusAndBody( monkeypatch: pytest.MonkeyPatch ) -> None:
   body = '<!DOCTYPE html><title>410 Not found</title>'

   def run( command: list[ str ], check: bool, capture_output: bool ) -> CompletedProcess[ bytes ]:
      Path( command[ command.index( '-o' ) + 1 ] ).write_text( body )
      return CompletedProcess( command, 0, b'410', b'' )

   AppStringProvider.format( 'checks.curlExited' )
   monkeypatch.setattr( 'tools.checks.website_page.subprocess.run', run )

   assert WebsitePage.read( 'https://www.torontozoo.com/events/veteran' ) == ( 410, body )


def stub_curl(
      monkeypatch: pytest.MonkeyPatch,
      returncodes: list[ int ],
      stderr: bytes ) -> list[ list[ str ] ]:
   calls: list[ list[ str ] ] = []
   remaining = list( returncodes )

   def run( command: list[ str ], check: bool, capture_output: bool ) -> CompletedProcess[ bytes ]:
      calls.append( command )

      if '-o' in command:
         Path( command[ command.index( '-o' ) + 1 ] ).write_text( 'page' )

      code = remaining.pop( 0 )

      if code != 0:
         return CompletedProcess( command, code, b'', stderr )

      if '-w' in command:
         return CompletedProcess( command, 0, b'200', b'' )

      return CompletedProcess( command, 0, b'page', b'' )

   monkeypatch.setattr( 'tools.checks.website_page.subprocess.run', run )
   monkeypatch.setattr( 'tools.checks.website_page.time.sleep', lambda seconds: None )
   return calls


def Test_FetchBytes_TestFirstAttemptSucceeds_ExpectOneCall(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = stub_curl( monkeypatch, [ 0 ], b'' )

   assert WebsitePage.fetch_bytes( 'https://www.torontozoo.com/alerts' ) == b'page'
   assert len( calls ) == 1


def Test_FetchBytes_TestSecondAttemptSucceeds_ExpectRetriedBody(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = stub_curl( monkeypatch, [ 28, 0 ], b'curl: (28)' )

   assert WebsitePage.fetch_bytes( 'https://www.torontozoo.com/alerts' ) == b'page'
   assert len( calls ) == 2


def Test_FetchBytes_TestEveryAttemptFails_ExpectMessageAndExitCode2(
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   url = 'https://www.torontozoo.com/alerts'
   calls = stub_curl( monkeypatch, [ 28 ] * WebsitePage.FETCH_ATTEMPTS, b'curl: (28)' )

   with pytest.raises( SystemExit ) as exit_info:
      WebsitePage.fetch_bytes( url )

   assert len( calls ) == WebsitePage.FETCH_ATTEMPTS
   assert exit_info.value.code == CheckExitCode.COULD_NOT_FINISH
   assert capsys.readouterr().err == AppStringProvider.format(
      'checks.couldNotReachWebsite',
      url=url,
   ) + '\n'


def Test_Read_TestFirstAttemptFails_ExpectRetriedStatus(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = stub_curl( monkeypatch, [ 28, 0 ], b'curl: (28)' )

   assert WebsitePage.read( 'https://www.torontozoo.com/events/veteran' ) == ( 200, 'page' )
   assert len( calls ) == 2
