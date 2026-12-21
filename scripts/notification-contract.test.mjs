import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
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
  assert.deepEqual(pbi.split(/\r?\n/).map(line => line.trim()).filter(line => line && !line.startsWith('- AC-')), [
    '# 通知の重複防止',
    '同一イベントIDの再送で通知が重複する。重複排除は1回の deliver 呼び出し（1バッチ）内に限る。',
    '外部API、永続化、並行処理は対象外。ローカルの配列で検証する。',
  ])
  const actual = criteria(pbi)
  assert.deepEqual(actual, criteria(readme))
  assert.deepEqual(actual, [
    '- AC-1: 同じ呼び出しの A,A は A、間に別 ID を挟む A,B,A も A,B になる。',
    '- AC-2: 本文が同じでも別 ID の A,B は A,B になる。',
    '- AC-3: 同じプロセスで A を別々の呼び出しに渡すと、各回 A が届き、合計 A,A になる（バッチ間では重複排除しない）。',
  ])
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
  for (const [ids, expected] of [['AA', 'A'], ['AB', 'AB'], ['ABA', 'AB'], ['BAB', 'BA'], ['A', 'A'], ['A', 'A']]) {
    const start = received.length
    deliver([...ids].map(id => ({ id, message: 'Ready' })), send)
    assert.deepEqual(received.slice(start), [...expected], ids)
  }
})

// AB and ABA both print A,B. Observe the actual inputs in a disposable copy.
test('smoke exercises the documented retries and shares a sink across batches', t => {
  const dir = mkdtempSync(join(tmpdir(), 'notification-smoke-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  for (const file of ['smoke.mjs', 'before.mjs', 'after.mjs']) {
    copyFileSync(new URL(file, example), join(dir, file === 'after.mjs' ? 'solution.mjs' : file))
  }
  writeFileSync(join(dir, 'after.mjs'), `
    import { deliver as solution } from './solution.mjs'
    import { appendFileSync } from 'node:fs'
    let lastSend
    export function deliver(events, send) {
      const record = [events.map(e => e.id).join(''), send === lastSend,
        new Set(events.map(e => e.message)).size, new Set(events).size]
      appendFileSync('calls.jsonl', JSON.stringify(record) + '\\n')
      lastSend = send
      solution(events, send)
    }
  `)
  execFileSync(process.execPath, ['smoke.mjs'], { cwd: dir })
  const calls = readFileSync(join(dir, 'calls.jsonl'), 'utf8').trim().split('\n').map(line => JSON.parse(line))
  assert.deepEqual(calls.map(([ids]) => ids), ['AA', 'AB', 'ABA', 'A', 'A'])
  assert.equal(calls[4][1], true, 'AC-3 must use the same send callback')
  assert.equal(calls[1][2], 1, 'AC-2 must use the same message')
  assert.equal(calls[0][3], 2, 'AC-1 must retry with a distinct object')
})
