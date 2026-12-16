import assert from 'node:assert/strict'
import { deliver as before } from './before.mjs'
import { deliver as after } from './after.mjs'

const a = { id: 'A', message: 'Ready' }
const b = { id: 'B', message: 'Ready' }

function check(label, deliver, events, expected) {
  const received = []
  deliver(events, event => received.push(event.id))
  assert.deepEqual(received, expected, label)
  console.log(label, received.join(','))
}

check('before: reproduced', before, [a, { ...a }], ['A', 'A'])
check('after: AC-1', after, [a, { ...a }], ['A'])
check('after: AC-2', after, [a, b], ['A', 'B'])
check('after: delayed retry', after, [a, b, { ...a }], ['A', 'B'])

const received = []
const send = event => received.push(event.id)
after([a], send)
assert.deepEqual(received, ['A'], 'AC-3 first batch')
after([{ ...a }], send)
assert.deepEqual(received, ['A', 'A'], 'AC-3 second batch')
console.log('after: AC-3 separate batches', received.join(','))
