import { Strings } from '../strings.js';
import { FormatString } from '../strings/formatString.js';

export class NewTabLink {
   static TARGET = '_blank';
   static REL = 'noopener noreferrer';

   static withNewTabHint(name) {
      return FormatString.formatString(Strings.common.opensInNewTab, { name });
   }

   static create(href, text) {
      const linkEl = document.createElement('a');

      linkEl.href = href;
      linkEl.target = NewTabLink.TARGET;
      linkEl.rel = NewTabLink.REL;
      linkEl.textContent = text;
      linkEl.setAttribute('aria-label', NewTabLink.withNewTabHint(text));

      return linkEl;
   }
}
