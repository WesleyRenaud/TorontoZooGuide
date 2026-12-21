import { JsRegexStart } from './jsRegexStart.js';

export class JsCommentRemover {
   static removeComments(source) {
      let out = '';
      let i = 0;
      let state = 'code';
      let previousCode = '';

      while (i < source.length) {
         const c = source[i];
         const n = source[i + 1];

         if (state === 'code') {
            if (c === '/' && n !== '/' && n !== '*' && JsRegexStart.canStartRegex(previousCode)) {
               out += c;
               i++;
               let inClass = false;

               while (i < source.length) {
                  const regexCharacter = source[i];
                  out += regexCharacter;

                  if (regexCharacter === '\\') {
                     out += source[++i] || '';
                     i++;
                     continue;
                  }

                  if (regexCharacter === '[') {
                     inClass = true;
                  } else if (regexCharacter === ']') {
                     inClass = false;
                  } else if (regexCharacter === '/' && !inClass) {
                     i++;
                     break;
                  } else if (regexCharacter === '\n') {
                     break;
                  }

                  i++;
               }

               previousCode = '/';
               continue;
            }

            if (c === '/' && n === '/') {
               out += '  ';
               i += 2;
               while (i < source.length && source[i] !== '\n') {
                  out += ' ';
                  i++;
               }
               continue;
            }
            if (c === '/' && n === '*') {
               out += '  ';
               i += 2;
               while (i < source.length && !(source[i] === '*' && source[i + 1] === '/')) {
                  out += source[i] === '\n' ? '\n' : ' ';
                  i++;
               }
               out += '  ';
               i += 2;
               continue;
            }
            if (c === "'") {
               state = 'squote';
               out += c;
               i++;
               continue;
            }
            if (c === '"') {
               state = 'dquote';
               out += c;
               i++;
               continue;
            }
            if (c === '\`') {
               state = 'template';
               out += c;
               i++;
               continue;
            }
            out += c;
            if (!/\s/.test(c)) {
               previousCode = c;
            }
            i++;
            continue;
         }

         if (state === 'squote') {
            out += c;
            if (c === '\\') {
               out += source[++i] || '';
               i++;
               continue;
            }
            if (c === "'") {
               state = 'code';
            }
            i++;
            continue;
         }

         if (state === 'dquote') {
            out += c;
            if (c === '\\') {
               out += source[++i] || '';
               i++;
               continue;
            }
            if (c === '"') {
               state = 'code';
            }
            i++;
            continue;
         }

         if (state === 'template') {
            out += c;
            if (c === '\\') {
               out += source[++i] || '';
               i++;
               continue;
            }
            if (c === '\`') {
               state = 'code';
               i++;
               continue;
            }
            i++;
         }
      }

      return out;
   }
}
