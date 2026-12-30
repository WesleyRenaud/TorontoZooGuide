from __future__ import annotations

from api_test_support.fake_handler import FakeHandler
from api_test_support.fake_handler import HandlerError
from api_test_support.fake_handler import SentFile
from api_test_support.fake_handler import SentHeader
from api_test_support.post_handler import make_handler
import pytest

from api.app_string_provider import AppStringProvider
import api.http_request_handler as server

NOT_FOUND = 'Not Found'
CLIENT_HOST = '127.0.0.1'
CLIENT_PORT = 12345
LOG_FORMAT = 'hello %s'
LOG_VALUE = 'world'
LOG_LINE = 'hello world'

def Test_SendFile_TestExistingStaticPage_ExpectServesHtml() -> None:
   handler = FakeHandler( path='/map.html' )

   server.HttpRequestHandler._send_file( handler, './pages/map.html', 'text/html' )

   assert handler.statuses == [ 200 ]
   assert SentHeader( 'Content-type', 'text/html' ) in handler.sent_headers
   assert handler.wfile.getvalue().startswith( b'<!DOCTYPE html>' )


def Test_SendFile_TestMapPage_ExpectRendersPinKey() -> None:
   handler = FakeHandler( path='/map.html' )

   server.HttpRequestHandler._send_file( handler, './pages/map.html', 'text/html' )

   content = handler.wfile.getvalue().decode( 'utf-8' )

   title = AppStringProvider.values()[ 'site.titles.map' ]

   assert '<title>{}</title>'.format( title ) in content
   assert '{{ site.titles.map }}' not in content
   assert 'class="map-pin-key"' in content
   assert 'Less likely on display' in content
   assert 'More likely on display' in content
   assert 'Off display for the season' in content
   assert 'aria-label="Less likely on display, More likely on display, Off display for the season"' in content
   assert '{{ map.pinKey.offDisplayForSeason }}' not in content
   assert 'Pin colors' not in content
   assert 'Number of animals on one pin' not in content
   assert 'map-pin-key-count' not in content
   assert '{{ map.pinKey.less }}' not in content


def Test_SendFile_TestAnimalsPage_ExpectRendersSharedHtmlStrings() -> None:
   handler = FakeHandler( path='/animals.html' )

   server.HttpRequestHandler._send_file( handler, './pages/animals.html', 'text/html' )

   content = handler.wfile.getvalue().decode( 'utf-8' )

   title = AppStringProvider.values()[ 'site.titles.animals' ]

   assert '<title>{}</title>'.format( title ) in content
   assert '{{ site.titles.animals }}' not in content


def Test_SendFile_TestAnimalsPage_ExpectRendersNavInStandardOrder() -> None:
   handler = FakeHandler( path='/animals.html' )

   server.HttpRequestHandler._send_file( handler, './pages/animals.html', 'text/html' )

   content = handler.wfile.getvalue().decode( 'utf-8' )

   nav_items = [
      '<a href="map.html">Map</a>',
      '<a href="animals.html" aria-current="page">Animals</a>',
      '<a href="https://www.torontozoo.com/meettheguardians">Meet The Guardians</a>',
      '<a href="https://www.torontozoo.com/wildencounters">Wild Encounters</a>',
      '<a href="itinerary.html">Itinerary</a>'
   ]

   nav_positions = [ content.index( item ) for item in nav_items ]

   assert nav_positions == sorted( nav_positions )


def Test_SendFile_TestItineraryPage_ExpectRendersStaticStrings() -> None:
   handler = FakeHandler( path='/itinerary.html' )

   server.HttpRequestHandler._send_file( handler, './pages/itinerary.html', 'text/html' )

   content = handler.wfile.getvalue().decode( 'utf-8' )

   title = AppStringProvider.values()[ 'site.titles.itinerary' ]

   assert '<title>{}</title>'.format( title ) in content
   assert '{{ site.titles.itinerary }}' not in content
   assert 'Itinerary panel' in content
   assert '{{ itinerary.aria.panel }}' not in content


def Test_SendFile_TestConsoleOperationsPage_ExpectRendersOperationStrings() -> None:
   handler = FakeHandler( path='/console-operations.html' )

   server.HttpRequestHandler._send_file( handler, './pages/console-operations.html', 'text/html' )

   content = handler.wfile.getvalue().decode( 'utf-8' )

   title = AppStringProvider.values()[ 'site.titles.operationsConsole' ]

   assert '<title>{}</title>'.format( title ) in content
   assert '{{ site.titles.operationsConsole }}' not in content
   assert 'Operations menu' in content
   assert 'Set animal as off display' in content
   assert '{{ panelTitles.offDisplay }}' not in content


def Test_SendFile_TestMissingFile_ExpectReturns404() -> None:
   handler = FakeHandler( path='/missing.html' )

   server.HttpRequestHandler._send_file( handler, './pages/missing.html' )

   assert handler.errors == [ HandlerError( 404, NOT_FOUND ) ]


@pytest.mark.parametrize(
   'path',
   [
      '/map.html',
      '/animals.html',
      '/itinerary.html',
      '/console-operations.html',
      '/styles/site.css',
      '/scripts/app.js',
      '/images/icon%20name.png'
   ]
)
def Test_DoGet_TestStaticRoutes_ExpectSendsFile( path: str ) -> None:
   handler = server.HttpRequestHandler.__new__( server.HttpRequestHandler )
   handler.path = path
   handler.statuses = []
   handler.files = []
   handler._send_file = lambda filepath, content_type=None: handler.files.append( SentFile( filepath, content_type ) )

   server.HttpRequestHandler.do_GET( handler )

   assert len( handler.files ) == 1


def Test_DoGet_TestUnknownRoute_ExpectReturns404() -> None:
   missing = server.HttpRequestHandler.__new__( server.HttpRequestHandler )
   missing.path = '/unknown'
   missing.errors = []
   missing.send_error = lambda code, message=None: missing.errors.append( ( code, message ) )

   server.HttpRequestHandler.do_GET( missing )

   assert missing.errors == [ ( 404, NOT_FOUND ) ]


def Test_DoPost_TestUnknownRoute_ExpectReturns404(
      stub_database_connection: None ) -> None:
   handler = make_handler( '/unknown-post-route' )

   server.HttpRequestHandler.do_POST( handler )

   assert handler.errors == [ HandlerError( 404, NOT_FOUND ) ]


def Test_LogMessage_TestQuietEnv_ExpectNoStderr(
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   monkeypatch.setenv( server.HttpRequestHandler.QUIET_HTTP_LOG_ENV, '1' )
   handler = server.HttpRequestHandler.__new__( server.HttpRequestHandler )
   handler.client_address = ( CLIENT_HOST, CLIENT_PORT )

   server.HttpRequestHandler.log_message( handler, LOG_FORMAT, LOG_VALUE )

   assert capsys.readouterr().err == ''


def Test_LogMessage_TestDefaultEnv_ExpectWritesStderr(
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   monkeypatch.delenv( server.HttpRequestHandler.QUIET_HTTP_LOG_ENV, raising=False )
   handler = server.HttpRequestHandler.__new__( server.HttpRequestHandler )
   handler.client_address = ( CLIENT_HOST, CLIENT_PORT )

   server.HttpRequestHandler.log_message( handler, LOG_FORMAT, LOG_VALUE )

   assert LOG_LINE in capsys.readouterr().err
