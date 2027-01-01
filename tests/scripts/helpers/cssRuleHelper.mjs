import { readFileSync } from 'node:fs';

const STYLES = readFileSync(new URL('../../../styles/styles.css', import.meta.url), 'utf8');

export function cssRuleBody(selector) {
   return STYLES.split(`\n${selector} {`)[1].split('}')[0];
}
