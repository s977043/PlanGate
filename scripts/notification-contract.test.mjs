import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'
import { deliver } from '../examples/notification-retry/after.mjs'

const example = new URL('../examples/notification-retry/', import.meta.url)
const guide = readFileSync(new URL('../docs/pages/guides/first-plan.md', import.meta.url), 'utf8')
const readme = readFileSync(new URL('README.md', example), 'utf8')

function criteria(text) {
  return text.split(/\r?\n/).map(line => line.trim()).filter(line => line.startsWith('- AC-'))
}

test('the exercise PBI contains exactly the three README criteria in order', () => {
  const blocks = [...guide.matchAll(/^cat > docs\/working\/TASK-0001\/pbi-input\.md <<'PBI'\r?\n([\s\S]*?)^PBI\r?$/gm)]
  assert.equal(blocks.length, 1, 'expected one PBI here-document')
  const pbi = blocks[0][1]
  assert.match(pbi, /重複排除は1回の deliver 呼び出し（1バッチ）内に限る。/)
  const actual = criteria(pbi)
  assert.deepEqual(actual, criteria(readme))
  assert.deepEqual(actual.map(line => line.split(':')[0]), ['- AC-1', '- AC-2', '- AC-3'])
  assert.match(actual[0], /A,A は A、.*A,B,A も A,B になる。$/)
  assert.match(actual[1], /本文が同じでも別 ID の A,B は A,B になる。$/)
  assert.match(actual[2], /別々の呼び出しに渡すと、各回 A が届き、合計 A,A になる（バッチ間では重複排除しない）。$/)
})

test('smoke exits successfully and matches the documented transcript', () => {
  const output = execFileSync(process.execPath, [fileURLToPath(new URL('smoke.mjs', example))], { encoding: 'utf8' })
  const expected = [
    'before: reproduced A,A',
    'after: AC-1 A',
    'after: AC-2 A,B',
    'after: delayed retry A,B',
    'after: AC-3 separate batches A,A',
  ].join('\n')
  assert.equal(output.trimEnd(), expected)
  assert.ok(readme.replaceAll('\r\n', '\n').includes('```text\n' + expected + '\n```'))
})

// Exercise the contract independently of the smoke script's assertions and labels.
test('AC-1/2/3 preserve first occurrence order and reset on each call', () => {
  const received = []
  const send = event => received.push(event.id)
  for (const [ids, expected] of [['AA', 'A'], ['AB', 'AB'], ['ABA', 'AB'], ['A', 'A'], ['A', 'A']]) {
    const start = received.length
    deliver([...ids].map(id => ({ id, message: 'Ready' })), send)
    assert.deepEqual(received.slice(start), [...expected], ids)
  }
})
