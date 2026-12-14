import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';

import { MapSvgIntegrity } from '../../../../tools/lint/mapSvgIntegrity.js';

const BELOW_MINIMUM_EXPECTED = 'below minimum expected';

test('Test_ValidateMapSvg_TestCommittedZooMap_ExpectNoViolations', () => {
   const violations = MapSvgIntegrity.validateMapSvg(MapSvgIntegrity.MAP_SVG_PATH);

   assert.deepEqual(violations, []);
});


test('Test_ZoomobileRouteMarkers_TestSeededLegs_ExpectOneToOneMapping', () => {
   const svg = fs.readFileSync(MapSvgIntegrity.MAP_SVG_PATH, 'utf8');
   const markerRows = JSON.parse(
      fs.readFileSync(
         path.resolve('api/seed/data/transportation_route_leg_marker.json'),
         'utf8'
      )
   );
   const svgMarkerIds = [
      ...svg.matchAll(/id="(zm-[sw]-\d{3})"/g),
   ].map((match) => match[1]);
   const seededMarkerIds = markerRows.map((row) => row.marker_id);

   assert.equal(svgMarkerIds.length, seededMarkerIds.length);
   assert.equal(new Set(svgMarkerIds).size, seededMarkerIds.length);
   assert.equal(new Set(seededMarkerIds).size, seededMarkerIds.length);
   assert.deepEqual(seededMarkerIds.toSorted(), svgMarkerIds.toSorted());
});


test('Test_ValidateMapSvg_TestTruncationAndMissingFragments_ExpectViolations', () => {
   const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'tzg-map-svg-'));
   const tempPath = path.join(tempDir, 'broken.svg');
   const content = [
      '<svg xmlns="http://www.w3.org/2000/svg">',
      '<defs>',
      '<image id="image38_2_6"/>',
      '</defs>',
      '</svg>',
   ].join('');
   fs.writeFileSync(tempPath, content);

   const violations = MapSvgIntegrity.validateMapSvg(tempPath);

   assert.ok(violations.some((violation) => violation.includes(BELOW_MINIMUM_EXPECTED)));
   assert.ok(violations.some((violation) => violation.includes('image39_2_6')));
   assert.ok(violations.some((violation) => violation.includes('zoomobile-route-winter')));
});


test('Test_ValidateMapSvg_TestKnownTruncationSize_ExpectViolations', () => {
   const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'tzg-map-svg-'));
   const tempPath = path.join(tempDir, 'truncated.svg');
   const closingTag = '</svg>';
   const padding = 'x'.repeat(MapSvgIntegrity.SUSPICIOUS_TRUNCATION_SIZE_BYTES - closingTag.length);
   fs.writeFileSync(tempPath, `${padding}${closingTag}`);

   const violations = MapSvgIntegrity.validateMapSvg(tempPath);

   assert.ok(violations.some((violation) => violation.includes('known truncation limit')));
   assert.ok(violations.some((violation) => violation.includes(BELOW_MINIMUM_EXPECTED)));
});


test('Test_ValidateMapSvg_TestMissingClosingTag_ExpectViolation', () => {
   const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'tzg-map-svg-'));
   const tempPath = path.join(tempDir, 'unclosed.svg');
   const content = `<svg>${MapSvgIntegrity.REQUIRED_FRAGMENTS.join('')}`;
   fs.writeFileSync(tempPath, content.padEnd(MapSvgIntegrity.MIN_FILE_SIZE_BYTES + 1, 'x'));

   const violations = MapSvgIntegrity.validateMapSvg(tempPath);

   assert.ok(violations.some((violation) => violation === 'file does not end with </svg>'));
});
