import { JsRepeatedFixturePlan } from './jsRepeatedFixturePlan.js';
import { JsSourceText } from './jsSourceText.js';
import { JsSyntaxTree } from './jsSyntaxTree.js';
import fs from 'node:fs';

export class JsRepeatedFixtureLiteralFixer {
   static quoteLiteral(value) {
      if (!value.includes("'") && !value.includes('\\')) {
         return `'${value}'`;
      }

      if (!value.includes('"') && !value.includes('\\')) {
         return `"${value}"`;
      }

      const escaped = value
         .replaceAll('\\', '\\\\')
         .replaceAll('`', '\\`')
         .replaceAll('${', '\\${');

      return `\`${escaped}\``;
   }

   static replacementText(node, parent, name) {
      const isKey = parent
         && (parent.type === 'Property' || parent.type === 'MethodDefinition' || parent.type === 'PropertyDefinition')
         && parent.key === node
         && parent.computed !== true;

      if (isKey) {
         return `[${name}]`;
      }

      return name;
   }

   static insertOffset(source, program) {
      let end = 0;

      program.body.forEach(statement => {
         if (statement.type === 'ImportDeclaration') {
            end = statement.range[1];
         }
      });

      if (source[end] === '\n' && source[end + 1] === '\n') {
         return end + 2;
      }

      if (source[end] === '\n') {
         return end + 1;
      }

      return end;
   }

   static fixRepeatedFixtureLiterals(fullPath) {
      const source = fs.readFileSync(fullPath, 'utf8');
      let program;

      try {
         program = JsSyntaxTree.parseModule(source);
      } catch {
         return;
      }

      const plan = JsRepeatedFixturePlan.repeatedFixturePlan(program);

      if (plan.size === 0) {
         return;
      }

      const edits = [];
      const inserted = [];

      plan.forEach((entry, value) => {
         const move = entry.keeper ? JsRepeatedFixturePlan.keeperMustMove(entry.keeper, entry.literals, program) : false;

         if (!entry.keeper) {
            inserted.push(`const ${entry.name} = ${this.quoteLiteral(value)};`);
         } else if (move) {
            const [start, end] = JsSourceText.statementSpan(source, entry.keeper.statement);
            inserted.push(source.slice(start, end).replace(/^\n+|\n+$/g, ''));
            edits.push({ start, end, text: '' });
         }

         entry.literals.forEach(literal => {
            if (entry.keeper && literal.node === entry.keeper.init) {
               return;
            }

            const [start, end] = literal.node.range;
            edits.push({
               start,
               end,
               text: this.replacementText(literal.node, literal.parent, entry.name),
            });
         });
      });

      if (edits.length === 0 && inserted.length === 0) {
         return;
      }

      edits.sort((left, right) => left.start - right.start);

      for (let index = 1; index < edits.length; index += 1) {
         if (edits[index - 1].end > edits[index].start) {
            return;
         }
      }

      let updated = source;

      for (let index = edits.length - 1; index >= 0; index -= 1) {
         const edit = edits[index];
         updated = `${updated.slice(0, edit.start)}${edit.text}${updated.slice(edit.end)}`;
      }

      if (inserted.length > 0) {
         let insertAt = this.insertOffset(source, program);
         let delta = 0;

         edits.forEach(edit => {
            if (edit.start >= insertAt) {
               return;
            }

            delta += edit.text.length - (edit.end - edit.start);
         });

         insertAt += delta;
         let block = `${inserted
            .sort((left, right) => {
               const leftName = left.match(/const\s+([A-Za-z0-9_$]+)/)?.[1] ?? left;
               const rightName = right.match(/const\s+([A-Za-z0-9_$]+)/)?.[1] ?? right;
               return leftName < rightName ? -1 : 1;
            })
            .join('\n')}\n`;

         if (insertAt > 0 && updated[insertAt - 1] === '\n' && updated.slice(insertAt - 2, insertAt) !== '\n\n') {
            block = `\n${block}`;
         }

         const followsConstant = updated.slice(insertAt).startsWith('const ');

         if (insertAt < updated.length && updated[insertAt] !== '\n' && !followsConstant) {
            block = `${block}\n`;
         }

         updated = `${updated.slice(0, insertAt)}${block}${updated.slice(insertAt)}`;
      }

      if (updated !== source) {
         fs.writeFileSync(fullPath, updated);
      }
   }
}
