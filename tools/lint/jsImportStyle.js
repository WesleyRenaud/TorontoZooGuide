import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsImportStyle {
   static rootDirs = [path.resolve('scripts'), path.resolve('tools/lint'), path.resolve('tools/accessibility')];

   static shouldFix = process.argv.includes('--fix');

   static violations = [];

   static walk(dir) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walk(fullPath);
            return;
         }

         if (entry.isFile() && entry.name.endsWith('.js')) {
            this.checkFile(fullPath);
         }
      });
   }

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

   static checkFile(fullPath) {
      const source = fs.readFileSync(fullPath, 'utf8');
      const importBlock = this.getLeadingImportBlock(source);

      if (!importBlock) {
         return;
      }

      const relativePath = path.relative(process.cwd(), fullPath);
      let hasMultiNamedImport = false;

      importBlock.declarations.forEach(declaration => {
         const namedImports = this.getNamedImports(declaration);

         if (namedImports.length > 1) {
            hasMultiNamedImport = true;
            this.violations.push(FormatString.formatString(LintStrings.lint.messages.jsImportOneName, {
               path: relativePath,
               count: namedImports.length,
               names: namedImports.join(', '),
            }));
         }
      });

      // Multi-named imports must be fixed by hand; do not collapse them with --fix.
      if (hasMultiNamedImport) {
         return;
      }

      const currentBlock = source.slice(0, importBlock.endIndex).trim();
      const expectedBlock = this.formatImportBlock(importBlock.declarations);

      if (currentBlock === expectedBlock) {
         return;
      }

      this.violations.push(relativePath);

      if (this.shouldFix) {
         const rest = source.slice(importBlock.endIndex).replace(/^\s*/, '\n\n');
         fs.writeFileSync(fullPath, `${expectedBlock}${rest}`, 'utf8');
      }
   }

   static main() {
      this.violations = [];
      this.rootDirs.forEach(dir => this.walk(dir));

      if (this.violations.length > 0 && !this.shouldFix) {
         console.error(FormatString.formatString(LintStrings.lint.messages.jsImportHeader));
         this.violations.forEach(file => {
            console.error(file);
         });
         console.error(FormatString.formatString(LintStrings.lint.messages.jsImportFix));
         process.exit(1);
      }
      return 0;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsImportStyle.main());
      }
   }
}
