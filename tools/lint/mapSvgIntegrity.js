import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class MapSvgIntegrity {
   static MAP_SVG_PATH = path.resolve('images/map/zoo-map.svg');

   static SUSPICIOUS_TRUNCATION_SIZE_BYTES = 8 * 1024 * 1024;

   static MIN_FILE_SIZE_BYTES = 10 * 1024 * 1024;

   static TAIL_READ_BYTES = 500;

   static REQUIRED_FRAGMENTS = [
      'id="image38_2_6"',
      'id="image39_2_6"',
      'id="zoomobile-route-winter"',
      'id="zoomobile-route-summer"',
      'id="zm-w-001"',
      'id="zm-w-241"',
      'id="zm-s-001"',
      'id="zm-s-297"',
      'id="walk-graph" style="display: none;"',
      'id="walk-graph-path"',
      'stroke="black" fill="none"/>',
      '</defs>',
      'class="map-label-primary-svg"',
      'class="map-label-secondary-svg"',
   ];

   static readFileTail(filePath, byteCount) {
      const fd = fs.openSync(filePath, 'r');

      try {
         const { size } = fs.fstatSync(fd);
         const start = Math.max(0, size - byteCount);
         const length = size - start;
         const buffer = Buffer.alloc(length);

         fs.readSync(fd, buffer, 0, length, start);

         return buffer.toString('utf8');
      }
      finally {
         fs.closeSync(fd);
      }
   }

   static validateMapSvg(
         filePath,
         {
            readFile = fs.readFileSync,
            stat = fs.statSync,
            exists = fs.existsSync,
         } = {}) {
      const violations = [];

      if (!exists(filePath)) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.mapNotFound, {
            path: filePath,
         }));
         return violations;
      }

      const { size } = stat(filePath);

      if (size === this.SUSPICIOUS_TRUNCATION_SIZE_BYTES) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.mapExactSize, {
            size: this.SUSPICIOUS_TRUNCATION_SIZE_BYTES,
         }));
      }

      if (size < this.MIN_FILE_SIZE_BYTES) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.mapTooSmall, {
            size,
            minimum: this.MIN_FILE_SIZE_BYTES,
         }));
      }

      const head = readFile(filePath, 'utf8').slice(0, 500);

      if (!head.includes('<svg')) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.mapNoSvgStart));
      }

      const tail = this.readFileTail(filePath, this.TAIL_READ_BYTES);

      if (!tail.trimEnd().endsWith('</svg>')) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.mapNoSvgEnd));
      }

      const content = readFile(filePath, 'utf8');

      for (const fragment of this.REQUIRED_FRAGMENTS) {
         if (!content.includes(fragment)) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.mapMissingFragment, {
               fragment,
            }));
         }
      }

      return violations;
   }

   static main() {
      const violations = this.validateMapSvg(this.MAP_SVG_PATH);

      if (violations.length === 0) {
         return;
      }

      console.error(FormatString.formatString(LintStrings.lint.messages.mapFailedHeader));

      violations.forEach(violation => {
         console.error(FormatString.formatString(LintStrings.lint.messages.mapBullet, {
            violation,
         }));
      });

      process.exit(1);
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(MapSvgIntegrity.main());
      }
   }
}
