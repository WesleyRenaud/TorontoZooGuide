export class JsImportDeclaration {
   static getImportSource(declaration) {
      return declaration.match(/\sfrom\s+['"]([^'"]+)['"]/)?.[1] ?? declaration;
   }

   static getImportSortKey(declaration) {
      const source = this.getImportSource(declaration);
      const importedNames = this.getNamedImports(declaration);
      const firstImport = importedNames[0] ?? declaration;
      const normalizedSource = source.replace(/^(\.\.\/|\.\/)+/, '');

      return `${normalizedSource.toLowerCase()}\0${firstImport.toLowerCase()}`;
   }

   static getNamedImports(declaration) {
      const namedImportBody = declaration.match(/import\s*{\s*([\s\S]*?)\s*}\s*from/)?.[1];

      if (!namedImportBody) {
         return [];
      }

      return namedImportBody
         .split(',')
         .map(value => value.trim())
         .filter(Boolean);
   }

   static sortNamedImports(imports) {
      return [...imports].sort((left, right) => (
         left.toLowerCase().localeCompare(right.toLowerCase())
      ));
   }

   static formatNamedImportDeclaration(declaration) {
      const match = declaration.match(/import\s*{\s*([\s\S]*?)\s*}\s*from\s*(['"][^'"]+['"])/);

      if (!match) {
         return declaration.trim();
      }

      const namedImports = this.sortNamedImports(this.getNamedImports(declaration));
      const source = match[2];

      return `import { ${namedImports[0]} } from ${source};`;
   }

   static formatImportBlock(declarations) {
      return declarations
         .map(declaration => this.formatNamedImportDeclaration(declaration))
         .sort((left, right) => this.getImportSortKey(left).localeCompare(this.getImportSortKey(right)))
         .join('\n');
   }
}
