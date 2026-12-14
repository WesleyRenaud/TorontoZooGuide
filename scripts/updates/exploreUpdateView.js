import { ExploreCardImageHelper } from './exploreCardImageHelper.js';
import { ExploreUpdateCardHelper } from './exploreUpdateCardHelper.js';
import { Strings } from '../strings.js';

export class ExploreUpdateView {
   static createUpdateCard(update, isActive = false) {
      const cardEl = document.createElement('article');
      cardEl.className = 'explore-update-card';
      cardEl.hidden = !isActive;

      const metaEl = document.createElement('div');
      metaEl.className = 'explore-update-meta';
      metaEl.appendChild(ExploreUpdateCardHelper.createUpdateTypeEl(update));

      const titleEl = document.createElement('h3');
      titleEl.className = 'explore-update-title';
      titleEl.textContent = update.title || Strings.labels.update;

      const descriptionEl = document.createElement('p');
      descriptionEl.className = 'explore-update-description';
      descriptionEl.textContent = update.description || '';

      cardEl.append(metaEl, titleEl);

      if (update.has_image === true) {
         cardEl.appendChild(ExploreCardImageHelper.createImageEl('updates', update.title));
      }

      cardEl.appendChild(descriptionEl);
      return cardEl;
   }
}
