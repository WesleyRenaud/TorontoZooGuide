from __future__ import annotations

from datetime import date
from html import unescape
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.parse import unquote

from api.app_string_provider import AppStringProvider
from .check_exit_code import CheckExitCode
from .constants import Constants
from .date_patterns import DatePatterns
from .pattern_group import PatternGroup


class WebsitePage():
   BASE_URL = 'https://www.torontozoo.com'
   USER_AGENT = 'Mozilla/5.0'
   FETCH_ATTEMPTS = 3
   RETRY_PAUSE_SECONDS = 2
   ALERTS = 'alerts'
   ATTRACTIONS = 'attractions'
   GIFT_SHOPS = 'tz/giftshops'
   RESTAURANTS = 'tz/restaurants'
   ZOOMOBILE = 'tickets/zoomobile'
   COL3_TITLE_RE = re.compile( r'(?is)<div class="col3title">(?P<title>.*?)</div>' )
   COL3_OPENING_RE = re.compile( r'(?is)<(a|div) class="col3"[^>]*>' )
   OPENING_STATUS_RE = re.compile( r'(?is)<span class="opentxt">(?P<status>.*?)</span>' )
   FONT_STATUS_RE = re.compile(
      r'(?is)<font\b[^>]*\bcolor="#ac208d"[^>]*>(?P<status>.*?)</font>'
   )


   @classmethod
   def url( cls, page: str ) -> str:
      return f'{ cls.BASE_URL }/{ page }'


   @classmethod
   def is_absolute( cls, src: str ) -> bool:
      return src.startswith( ( 'http://', 'https://' ) )


   @classmethod
   def absolute_url( cls, src: str ) -> str:
      if cls.is_absolute( src ):
         return src

      if src.startswith( '//' ):
         return f'https:{ src }'

      if src.startswith( '/' ):
         return f'{ cls.BASE_URL }{ src }'

      return f'{ cls.BASE_URL }/{ src }'


   @classmethod
   def run_curl( cls, command: list[ str ], url: str ) -> subprocess.CompletedProcess[ bytes ]:
      result = subprocess.run(
         command,
         check=False,
         capture_output=True,
      )

      for _ in range( 1, cls.FETCH_ATTEMPTS ):
         if result.returncode == 0:
            return result

         time.sleep( cls.RETRY_PAUSE_SECONDS )
         result = subprocess.run(
            command,
            check=False,
            capture_output=True,
         )

      if result.returncode == 0:
         return result

      print(
         AppStringProvider.format( 'checks.couldNotReachWebsite', url=url ),
         file=sys.stderr,
      )
      raise SystemExit( CheckExitCode.COULD_NOT_FINISH )


   @classmethod
   def fetch_bytes( cls, url: str ) -> bytes:
      result = cls.run_curl(
         [ 'curl', '-fsS', '--max-time', '30', '-A', cls.USER_AGENT, url ],
         url,
      )

      return result.stdout


   @classmethod
   def fetch_text( cls, url: str ) -> str:
      return cls.fetch_bytes( url ).decode()


   @classmethod
   def read( cls, url: str ) -> tuple[ int, str ]:
      with tempfile.TemporaryDirectory() as folder:
         page = Path( folder ) / 'page'
         result = cls.run_curl(
            [
               'curl',
               '-sS',
               '--max-time',
               '30',
               '-A',
               cls.USER_AGENT,
               '-o',
               str( page ),
               '-w',
               '%{http_code}',
               url,
            ],
            url,
         )

         return int( result.stdout.decode() ), page.read_text()


   @classmethod
   def clean_html( cls, value: str ) -> str:
      text = re.sub( r'(?is)<[^>]+>', ' ', value )
      return re.sub( r'\s+', ' ', unescape( text ) ).strip()


   @classmethod
   def is_closed_for_season_status( cls, status: str | None, today: date ) -> bool:
      if status == None:
         return False

      cleaned = cls.clean_html( status ).casefold()

      if AppStringProvider.format( 'checks.closedForSeason' ) in cleaned:
         return True

      ended = DatePatterns.through_date( cleaned, today )
      return ended != None and ended < today


   @classmethod
   def opening_status( cls, body: str ) -> str | None:
      return PatternGroup.first(
         body,
         'status',
         cls.OPENING_STATUS_RE,
         cls.FONT_STATUS_RE,
      )


   @classmethod
   def is_seasonally_closed( cls, body: str, today: date ) -> bool:
      return cls.is_closed_for_season_status( cls.opening_status( body ), today )


   @classmethod
   def col3_openings( cls, page_html: str ) -> list[ re.Match[ str ] ]:
      return list( cls.COL3_OPENING_RE.finditer( page_html ) )


   @classmethod
   def col3_title( cls, html: str ) -> str:
      match = cls.COL3_TITLE_RE.search( html )
      return cls.clean_html( match.group( 'title' ) )


   @classmethod
   def clean_website_name( cls, href: str ) -> str:
      return unescape( unquote( href ) ).replace( '+', ' ' ).strip()


   @classmethod
   def normalize_name( cls, name: str ) -> str:
      text = (
         name
         .replace( '\u2018', "'" )
         .replace( '\u2019', "'" )
         .replace( '\u201b', "'" )
      )
      text = re.sub( r'\s*\([^)]*\)', '', text )
      text = re.sub( f'[{ Constants.DASHES }{ Constants.MIDDLE_DOT }]', ' ', text )
      text = text.casefold()
      return re.sub( r'\s+', ' ', text ).strip()


   @classmethod
   def normalize_path( cls, url: str ) -> str:
      trimmed = url.split( '?', 1 )[ 0 ].strip()

      if '://' in trimmed:
         trimmed = trimmed.split( '://', 1 )[ 1 ]
         trimmed = trimmed.split( '/', 1 )[ 1 ] if '/' in trimmed else ''

      return trimmed.strip( '/' ).casefold()
