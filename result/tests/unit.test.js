'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { buildResults } = require('../src/results');
const { loadConfig } = require('../src/config');

const labels = { a: 'Cats', b: 'Dogs' };

test('buildResults: zero votes gives 0% and no division by zero', () => {
  const r = buildResults({}, labels);
  assert.strictEqual(r.total, 0);
  assert.deepStrictEqual(r.options.map((o) => o.percentage), [0, 0]);
});

test('buildResults: percentages are calculated and rounded to 1 decimal', () => {
  const r = buildResults({ a: 1, b: 2 }, labels);
  assert.strictEqual(r.total, 3);
  assert.strictEqual(r.options[0].percentage, 33.3);
  assert.strictEqual(r.options[1].percentage, 66.7);
  assert.strictEqual(r.options[0].label, 'Cats');
});

test('buildResults: one-sided vote', () => {
  const r = buildResults({ b: 5 }, labels);
  assert.deepStrictEqual(r.options.map((o) => o.percentage), [0, 100]);
});

test('loadConfig: requires POSTGRES_PASSWORD', () => {
  assert.throws(() => loadConfig({}), /POSTGRES_PASSWORD/);
});

test('loadConfig: reads env and applies defaults', () => {
  const c = loadConfig({ POSTGRES_PASSWORD: 'x', RESULT_PORT: '9000', OPTION_A_LABEL: 'Tea' });
  assert.strictEqual(c.port, 9000);
  assert.strictEqual(c.db.host, 'localhost');
  assert.strictEqual(c.labels.a, 'Tea');
});

test('loadConfig: rejects non-integer numbers', () => {
  assert.throws(() => loadConfig({ POSTGRES_PASSWORD: 'x', RESULT_PORT: 'abc' }), /RESULT_PORT/);
});
