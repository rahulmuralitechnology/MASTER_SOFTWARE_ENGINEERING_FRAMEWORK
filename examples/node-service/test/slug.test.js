import assert from 'node:assert/strict';
import { test } from 'node:test';
import { slugify } from '../src/slug.js';

test('[FR-001] converts a title to a lowercase hyphenated slug', () => {
  assert.equal(slugify('Hello World Again'), 'hello-world-again');
});

test('[FR-001] collapses repeated separators and trims edges', () => {
  assert.equal(slugify('  --Hello,   World!--  '), 'hello-world');
});

test('[FR-002] removes diacritics', () => {
  assert.equal(slugify('Crème Brûlée à Paris'), 'creme-brulee-a-paris');
});

test('[FR-002] drops characters outside a-z and 0-9', () => {
  assert.equal(slugify('Price: ₹500 / 50% off'), 'price-500-50-off');
});

test('[FR-003] limits length without a trailing hyphen', () => {
  assert.equal(slugify('alpha beta gamma', 11), 'alpha-beta');
});

test('[FR-004] rejects non-string input', () => {
  assert.throws(() => slugify(42), TypeError);
  assert.throws(() => slugify(null), TypeError);
});
