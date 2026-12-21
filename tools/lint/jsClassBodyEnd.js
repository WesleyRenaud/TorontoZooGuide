import { JsRegexStart } from './jsRegexStart.js';

export class JsClassBodyEnd {
   static findClosingBrace(source, openIdx) {
      let depth = 0;
      let state = 'code';
      let previousCode = '';
      let regexClass = false;

      for (let i = openIdx; i < source.length; i++) {
         const c = source[i];
         const next = source[i + 1];

         if (state === 'code') {
            if (c === "'" || c === '"' || c === '\`') {
               state = c;
               continue;
            }

            if (c === '/' && next === '/') {
               i = source.indexOf('\n', i);
               continue;
            }

            if (c === '/' && JsRegexStart.canStartRegex(previousCode)) {
               state = 'regex';
               regexClass = false;
               continue;
            }

            if (c === '{') {
               depth++;
            } else if (c === '}') {
               depth--;
               if (depth === 0) {
                  return i;
               }
            }

            if (!/\s/.test(c)) {
               previousCode = c;
            }

            continue;
         }

         if (c === '\\') {
            i++;
            continue;
         }

         if (state === 'regex') {
            if (c === '[') {
               regexClass = true;
            } else if (c === ']') {
               regexClass = false;
            } else if (c === '/' && !regexClass) {
               state = 'code';
               previousCode = '/';
            }

            continue;
         }

         if (c === state) {
            state = 'code';
            previousCode = c;
         }
      }

      return -1;
   }
}
