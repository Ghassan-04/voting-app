'use strict';

const OPTION_KEYS = ['a', 'b'];

/** Pure function: turn {a: n, b: n} counts into the payload sent to browsers. */
function buildResults(counts, labels) {
  const total = OPTION_KEYS.reduce((sum, key) => sum + (counts[key] || 0), 0);
  return {
    total,
    options: OPTION_KEYS.map((key) => {
      const votes = counts[key] || 0;
      return {
        key,
        label: labels[key],
        votes,
        percentage: total === 0 ? 0 : Math.round((votes / total) * 1000) / 10,
      };
    }),
  };
}

/** Reads vote counts from PostgreSQL (parameter-free, fixed query). */
async function fetchResults(pool, labels) {
  const { rows } = await pool.query(
    'SELECT selected_option, COUNT(*)::int AS votes FROM votes GROUP BY selected_option'
  );
  const counts = {};
  for (const row of rows) counts[row.selected_option] = row.votes;
  return buildResults(counts, labels);
}

module.exports = { buildResults, fetchResults };
