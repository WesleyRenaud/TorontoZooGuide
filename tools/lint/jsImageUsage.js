import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { AssetKeyNormalizer } from '../../scripts/assets/assetKeyNormalizer.js';
import { DetailImageBuilder } from '../../scripts/assets/detailImageBuilder.js';
import { IconUrlBuilder } from '../../scripts/assets/iconUrlBuilder.js';
import { IconUrlProvider } from '../../scripts/assets/iconUrlProvider.js';
import { LikelihoodColors } from '../../scripts/likelihood/likelihoodColors.js';
import { MarkerTypeRendererFactory } from '../../scripts/markers/markerTypeRendererFactory.js';
import { MarkerVisualHelper } from '../../scripts/markers/markerVisualHelper.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';


export class JsImageUsage {
   static ROOT = process.cwd();

   static PRODUCTION_DIRS = [
      'api',
      'images',
      'pages',
      'scripts',
      'shared',
      'styles',
      'tools',
   ];

   static PRODUCTION_EXTENSIONS = ['.css', '.html', '.js', '.json', '.mjs', '.py', '.svg'];

   static LITERAL_PATH_PATTERN = /(?:\.\.\/|\.\/|\/)?(images\/[A-Za-z0-9_./-]+\.(?:gif|ico|jpeg|jpg|png|svg|webp))/gi;

   static ANIMALS_KEY = 'animals';

   static GUARDIANS_TALKS_KEY = 'guardians-talks';

   static GUEST_SERVICES_KEY = 'guest-services';

   static EVENT_SITES_KEY = 'event-sites';

   static OPEN_TOKEN = MarkerVisualHelper.getLikelihoodVisual(100).iconToken;

   static CLOSED_TOKEN = MarkerTypeRendererFactory.CLOSED_RESTROOM_ICON_TOKEN;

   static OFF_DISPLAY_TOKEN = MarkerTypeRendererFactory.OFF_DISPLAY_FOR_SEASON_VISUAL.iconToken;


   static walkFiles(dir, files = []) {
      if (!fs.existsSync(dir)) {
         return files;
      }

      fs.readdirSync(dir, { withFileTypes: true }).forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            if (entry.name === 'node_modules' || entry.name === 'tests') {
               return;
            }

            this.walkFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && this.PRODUCTION_EXTENSIONS.includes(path.extname(entry.name))) {
            files.push(fullPath);
         }
      });

      return files;
   }


   static productionText() {
      return this.PRODUCTION_DIRS
         .flatMap(dir => this.walkFiles(path.join(this.ROOT, dir)))
         .map(fullPath => fs.readFileSync(fullPath, 'utf8'))
         .join('\n');
   }


   static catalogueRecords() {
      const result = spawnSync('python3', ['-m', 'tools.lint.image_catalogue'], {
         cwd: this.ROOT,
         encoding: 'utf8',
      });

      if (result.status !== 0) {
         throw new Error(result.stderr || LintStrings.lint.messages.imageCatalogueApiReadFailed);
      }

      return JSON.parse(result.stdout);
   }


   static relativePath(value) {
      return String(value || '')
         .replace(/^url\("?/, '')
         .replace(/"?\)$/, '')
         .replace(/^\.\.\//, '')
         .replace(/^\//, '');
   }


   static addPath(usedPaths, value) {
      const imagePath = this.relativePath(value);

      if (imagePath) {
         usedPaths.add(imagePath);
      }
   }


   static colorTokens() {
      return LikelihoodColors.LIKELIHOOD_COLORS.map(color => color.replace('#', ''));
   }


   static likelihoodTokens() {
      return [this.OPEN_TOKEN, ...this.colorTokens()];
   }


   static addDetailImages(usedPaths, directory, names) {
      names.forEach(name => {
         this.addPath(usedPaths, DetailImageBuilder.buildDetailImageSrc(directory, name));
      });
   }


   static addAnimalImages(usedPaths, rows) {
      rows.forEach(row => {
         const exhibit = AssetKeyNormalizer.normalize(row.exhibit);
         const species = AssetKeyNormalizer.normalize(row.species);

         this.addPath(
            usedPaths,
            DetailImageBuilder.buildDetailImageSrcFromParts([
               this.ANIMALS_KEY,
               row.exhibit,
               row.species,
            ])
         );

         if (exhibit && species) {
            usedPaths.add(`images/icons/animals/${exhibit}/${species}/${species}.png`);
         }

         [this.OFF_DISPLAY_TOKEN, ...this.colorTokens()].forEach(token => {
            this.addPath(
               usedPaths,
               IconUrlBuilder.buildAnimalIconPath(row.exhibit, row.species, token)
            );
         });
      });
   }


   static addAttractionIcons(usedPaths, names) {
      names.forEach(name => {
         [this.OPEN_TOKEN, this.OFF_DISPLAY_TOKEN, ...this.colorTokens()].forEach(token => {
            this.addPath(usedPaths, IconUrlBuilder.buildAttractionIconPath(name, token));
         });
      });
   }


   static addGenericIcons(usedPaths, iconName, tokens) {
      tokens.forEach(token => {
         this.addPath(usedPaths, IconUrlBuilder.buildGenericIconPath(iconName, token));
      });
   }


   static addGuardiansTalkImages(usedPaths, rows) {
      rows.forEach(row => {
         this.addPath(
            usedPaths,
            DetailImageBuilder.buildDetailImageSrcFromParts([
               this.GUARDIANS_TALKS_KEY,
               row.location,
               row.name,
            ])
         );
      });
   }


   static catalogueUsedPaths() {
      const usedPaths = new Set();
      const catalogue = this.catalogueRecords();

      Object.keys(catalogue).forEach(directory => {
         if (
            directory === this.ANIMALS_KEY
            || directory === this.GUARDIANS_TALKS_KEY
            || directory === this.GUEST_SERVICES_KEY
            || directory === this.EVENT_SITES_KEY
         ) {
            return;
         }

         this.addDetailImages(usedPaths, directory, catalogue[directory]);
      });
      this.addAnimalImages(usedPaths, catalogue[this.ANIMALS_KEY]);
      this.addGuardiansTalkImages(usedPaths, catalogue[this.GUARDIANS_TALKS_KEY]);
      this.addAttractionIcons(usedPaths, catalogue.attractions);
      ['restaurant', 'gift-shop'].forEach(iconName => {
         this.addGenericIcons(usedPaths, iconName, [
            this.OFF_DISPLAY_TOKEN,
            ...this.likelihoodTokens(),
         ]);
      });
      this.addGenericIcons(usedPaths, 'restroom', [
         this.CLOSED_TOKEN,
         ...this.likelihoodTokens(),
      ]);
      this.addGenericIcons(usedPaths, 'drinking-fountain', [
         this.CLOSED_TOKEN,
         this.OFF_DISPLAY_TOKEN,
         ...this.likelihoodTokens(),
      ]);
      catalogue[this.GUEST_SERVICES_KEY].forEach(serviceType => {
         this.addPath(usedPaths, IconUrlProvider.getGuestServiceIconUrl(serviceType));
      });
      catalogue[this.EVENT_SITES_KEY].forEach(name => {
         this.addPath(usedPaths, IconUrlProvider.getEventSiteIconUrl(name));
      });

      return usedPaths;
   }


   static literalUsedPaths(productionText) {
      return new Set(
         [...productionText.matchAll(this.LITERAL_PATH_PATTERN)].map(match => match[1])
      );
   }


   static usedPaths(productionText) {
      return new Set([
         ...this.literalUsedPaths(productionText),
         ...this.catalogueUsedPaths(),
      ]);
   }


   static isUsed(definition, usedPaths) {
      return usedPaths.has(definition.path);
   }
}
