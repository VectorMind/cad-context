/** Draft quality: what the server accepts and what the viewer may claim. */
import assert from 'node:assert/strict';
import test from 'node:test';

import { RegenerationScheduler, shownQuality } from '../src/components/regeneration.ts';
import { checkParameters } from '../src/server/exposure.ts';

const exposed = {
  generator: 'ball',
  draft: { spacing: 1 },
  parameters: [{ name: 'radius', type: 'number', minimum: 5, maximum: 12, options: null }],
};

test('a draft parameter is accepted only with its declared value', () => {
  assert.deepEqual(checkParameters(exposed, { radius: 6, spacing: 1 }), { radius: 6, spacing: 1 });
  assert.deepEqual(checkParameters(exposed, { radius: 6 }), { radius: 6 });
  assert.throws(() => checkParameters(exposed, { spacing: 0.01 }), /not editable/);
  assert.throws(() => checkParameters(exposed, { toString: 1 }), /not editable/);
});

test('the shown quality follows the result, not the request', () => {
  assert.equal(shownQuality({}, { spacing: 1 }), null);
  assert.equal(shownQuality({ spacing: 1 }, {}), null);
  assert.equal(shownQuality({ spacing: 1 }, { spacing: 1 }), 'draft');
  assert.equal(shownQuality({ spacing: 1 }, { spacing: 0.25 }), 'final');
});

test('a failed final build keeps the parameters of the model on display', async () => {
  const replies = [
    { seq: 1, artifacts: { glb: 'a' }, params: { spacing: 1 } },
    { seq: 2, error: 'too slow' },
  ];
  let state;
  const scheduler = new RegenerationScheduler({
    generator: 'ball',
    send: async () => replies.shift(),
    onState: (next) => {
      state = next;
    },
    debounceMs: 0,
  });
  for (const params of [{ spacing: 1 }, {}]) {
    scheduler.request(params);
    await new Promise((done) => setTimeout(done, 20));
  }
  assert.equal(state.error, 'too slow');
  assert.equal(shownQuality({ spacing: 1 }, state.params), 'draft');
});
