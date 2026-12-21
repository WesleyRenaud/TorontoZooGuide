export class JsRegexStart {
   static canStartRegex(previousCode) {
      return previousCode === '' || /[([{:;,=!?&|~^%*+\-<>]/.test(previousCode);
   }
}
