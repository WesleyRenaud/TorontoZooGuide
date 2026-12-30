export class ValueNormalizer {
   static asArray(value) {
      return Array.isArray(value) ? value : [];
   }

   static asObject(value) {
      return value && typeof value === 'object'
         ? value
         : {};
   }

   static asString(value) {
      if (value === null) {
         return '';
      }

      if (value === undefined) {
         return '';
      }

      return String(value);
   }

   static asTrimmedString(value) {
      return ValueNormalizer.asString(value).trim();
   }

   static normalizeForMatching(value) {
      return ValueNormalizer.asTrimmedString(value)
         .toLowerCase()
         .normalize('NFD')
         .replace(/\p{Mn}/gu, '');
   }

   static asTrimmedStringList(values) {
      return ValueNormalizer.asArray(values)
         .map(ValueNormalizer.asTrimmedString)
         .filter(Boolean);
   }

   static asNullableString(value) {
      const stringValue = ValueNormalizer.asTrimmedString(value);
      return stringValue || null;
   }

   static asBoolean(value) {
      return value === true;
   }

   static normalizeNumber(value) {
      const number = Number(value);
      return Number.isFinite(number) ? number : null;
   }

   static asPositiveFiniteNumber(value) {
      const number = ValueNormalizer.normalizeNumber(value);
      return number != null && number > 0 ? number : null;
   }
}
