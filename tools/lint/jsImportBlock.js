export class JsImportBlock {
   static getLeadingImportBlock(source) {
      let cursor = 0;
      const declarations = [];

      while (cursor < source.length) {
         const whitespace = source.slice(cursor).match(/^\s*/)?.[0] ?? '';
         const importStart = cursor + whitespace.length;

         if (!source.startsWith('import ', importStart)) {
            break;
         }

         const declarationEnd = source.indexOf(';', importStart);

         if (declarationEnd === -1) {
            break;
         }

         declarations.push(source.slice(importStart, declarationEnd + 1));
         cursor = declarationEnd + 1;
      }

      if (declarations.length === 0) {
         return null;
      }

      return {
         endIndex: cursor,
         declarations,
      };
   }
}
