
export class JsSourceText {
   static lineNumberAtIndex(source, index) {
      let line = 1;

      for (let i = 0; i < index && i < source.length; i += 1) {
         if (source[i] === '\n') {
            line += 1;
         }
      }

      return line;
   }

   static lineStartIndex(source, line) {
      if (line <= 1) {
         return 0;
      }

      let currentLine = 1;

      for (let index = 0; index < source.length; index += 1) {
         if (source[index] !== '\n') {
            continue;
         }

         currentLine += 1;

         if (currentLine === line) {
            return index + 1;
         }
      }

      return source.length;
   }

   static statementSpan(source, statement) {
      return [
         this.lineStartIndex(source, statement.loc.start.line),
         this.lineStartIndex(source, statement.loc.end.line + 1),
      ];
   }
}
