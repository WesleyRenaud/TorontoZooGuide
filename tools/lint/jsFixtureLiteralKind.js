export class JsFixtureLiteralKind {
   static FIXTURE_CLOCK_RE = /^\d{1,2}:\d{2}(?: [AP]M)?$/;

   static FIXTURE_DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

   static FIXTURE_SQL_RE = /\b(?:SELECT|INSERT|UPDATE|DELETE|FROM|VALUES)\b/i;

   static fixtureLiteralKind(value) {
      if (this.FIXTURE_CLOCK_RE.test(value)) {
         return 'clock';
      }

      if (this.FIXTURE_DATE_RE.test(value)) {
         return 'date';
      }

      if (value.includes('\n') || this.FIXTURE_SQL_RE.test(value)) {
         return null;
      }

      const words = value.match(/[A-Za-z0-9]+/g) ?? [];

      if (!value.includes(' ') || words.length === 0 || Math.max(...words.map(word => word.length)) < 2) {
         return null;
      }

      if (![...value].some(character => /\p{L}/u.test(character))) {
         return null;
      }

      return 'phrase';
   }
}
