export class RevealScroller {
   static scrollIntoView(element, controlEl = element) {
      element.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      controlEl.scrollIntoView({ block: 'nearest', inline: 'nearest' });
   }
}
