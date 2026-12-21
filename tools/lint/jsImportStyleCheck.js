import { JsImportBlock } from './jsImportBlock.js';
import { JsImportDeclaration } from './jsImportDeclaration.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsImportStyleCheck {
   static checkFile(fullPath, shouldFix) {
      const source = fs.readFileSync(fullPath, 'utf8');
      const importBlock = JsImportBlock.getLeadingImportBlock(source);

      if (!importBlock) {
         return [];
      }

      const relativePath = path.relative(process.cwd(), fullPath);
      const violations = [];

      importBlock.declarations.forEach(declaration => {
         const namedImports = JsImportDeclaration.getNamedImports(declaration);

         if (namedImports.length > 1) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.jsImportOneName, {
               path: relativePath,
               count: namedImports.length,
               names: namedImports.join(', '),
            }));
         }
      });

      // Multi-named imports must be fixed by hand; do not collapse them with --fix.
      if (violations.length > 0) {
         return violations;
      }

      const currentBlock = source.slice(0, importBlock.endIndex).trim();
      const expectedBlock = JsImportDeclaration.formatImportBlock(importBlock.declarations);

      if (currentBlock === expectedBlock) {
         return violations;
      }

      violations.push(relativePath);

      if (shouldFix) {
         const rest = source.slice(importBlock.endIndex).replace(/^\s*/, '\n\n');
         fs.writeFileSync(fullPath, `${expectedBlock}${rest}`, 'utf8');
      }

      return violations;
   }
}
