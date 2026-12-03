'use strict';
// Integration test against a REAL PostgreSQL (schema from db/init must already be applied).
// Skipped unless POSTGRES_PASSWORD is set. Uses a random-UUID vote rows and cleans them up.
const test = require('node:test');
const assert = require('node:assert');
const crypto = require('node:crypto');
const { io: connect } = require('socket.io-client');
const { loadConfig } = require('../src/config');
const { createLogger } = require('../src/logger');
const { createPool } = require('../src/db');
const { createServer } = require('../src/server');

const skip = process.env.POSTGRES_PASSWORD ? false : 'POSTGRES_PASSWORD not set';

test('result service: health, API and real-time Socket.IO updates', { skip }, async () => {
  const config = { ...loadConfig(), port: 0, pollIntervalMs: 100 };
  const logger = createLogger('error');
  const pool = createPool(config.db, logger);
  const server = createServer({ config, pool, logger });
  await server.start();
  const base = `http://localhost:${server.httpServer.address().port}`;
  const inserted = [];
  let client;

  try {
    const health = await fetch(`${base}/health`);
    assert.strictEqual(health.status, 200);

    const before = await (await fetch(`${base}/api/results`)).json();

    client = connect(base, { transports: ['websocket'] });
    const updates = [];
    client.on('results', (r) => updates.push(r));
    await new Promise((resolve) => client.on('connect', resolve));

    // insert a vote directly, as the worker would, and wait for the push
    const id = crypto.randomUUID();
    inserted.push(id);
    await pool.query(
      'INSERT INTO votes (vote_id, selected_option, cast_at) VALUES ($1, $2, now())',
      [id, 'a']
    );
    const deadline = Date.now() + 5000;
    while (Date.now() < deadline && !updates.some((u) => u.total === before.total + 1)) {
      await new Promise((r) => setTimeout(r, 50));
    }
    const last = updates[updates.length - 1];
    assert.ok(last, 'received at least one results event');
    assert.strictEqual(last.total, before.total + 1);
    assert.strictEqual(last.options[0].votes, before.options[0].votes + 1);
  } finally {
    if (client) client.close();
    if (inserted.length) await pool.query('DELETE FROM votes WHERE vote_id = ANY($1::uuid[])', [inserted]);
    await server.stop();
    await pool.end();
  }
});

test('result service: /health returns 503 when the database is unreachable', { skip }, async () => {
  const config = { ...loadConfig(), port: 0 };
  config.db.port = 1; // nothing listens here
  const logger = createLogger('error');
  const pool = createPool(config.db, logger);
  const server = createServer({ config, pool, logger });
  await server.start();
  try {
    const res = await fetch(`http://localhost:${server.httpServer.address().port}/health`);
    assert.strictEqual(res.status, 503);
  } finally {
    await server.stop();
    await pool.end();
  }
});
