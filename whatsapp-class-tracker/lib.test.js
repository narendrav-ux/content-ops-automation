const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const { youtubeIds, parseTitle, fileKind, isAllowed, dateParts, safeName } = require('./lib');

// Load the Apps Script file; its helpers do not need Google services
const gs = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'apps-script.gs'), 'utf8'), gs);

test('finds each YouTube link once', () => {
  const text = 'https://youtu.be/abcdefghijk and https://www.youtube.com/watch?list=x&v=abcdefghijk https://youtube.com/live/12345678901';
  assert.deepStrictEqual(youtubeIds(text), ['abcdefghijk', '12345678901']);
  assert.deepStrictEqual(youtubeIds('no link'), []);
});

test('reads the lecture number and topic', () => {
  assert.deepStrictEqual(parseTitle('Lecture 31 - Functions Part 5'), { no: 31, topic: 'Functions Part 5' });
  assert.deepStrictEqual(parseTitle('Doubt session'), { no: null, topic: 'Doubt session' });
  assert.deepStrictEqual(parseTitle(null), { no: null, topic: 'Unknown topic' });
});

test('separates assignments from notes', () => {
  assert.strictEqual(fileKind('Week 2.pdf'), 'assignment');
  assert.strictEqual(fileKind('Homework 3.ipynb', ['homework']), 'assignment');
  assert.strictEqual(fileKind('lists.ipynb', ['homework']), 'notes');
});

test('accepts only listed senders', () => {
  const allowed = ['Asha Teacher', '+91 90000 00001'];
  assert.ok(isAllowed(['~asha teacher'], '', allowed));
  assert.ok(isAllowed([undefined], '919000000001', allowed));
  assert.ok(!isAllowed(['A Student'], '919000000002', allowed));
});

test('the bot and the sheet build the same time key', () => {
  for (const iso of ['2026-10-16T17:56:00Z', '2026-10-16T18:35:00Z', '2026-10-17T06:40:00Z']) {
    const p = dateParts(Date.parse(iso) / 1000);
    assert.strictEqual(gs.timeKey_(p.date, p.time), p.timeKey);
  }
  assert.strictEqual(gs.timeKey_('16 Oct 2026', '11:26 PM'), 202610162326);
  assert.strictEqual(gs.timeKey_('bad', 'bad'), null);
});

test('a file goes to the first lecture posted after it', () => {
  const rows = [['', '', '16 Oct 2026', '11:00 PM'], ['', '', '18 Oct 2026', '10:00 AM'], ['', '', '17 Oct 2026', '09:00 AM']];
  assert.strictEqual(gs.lectureIndex_(rows, 202610162330), 2);
  assert.strictEqual(gs.lectureIndex_(rows, 202610190000), -1);
});

test('removes characters Windows does not allow in file names', () => {
  assert.strictEqual(safeName('a/b:c?.pdf'), 'a_b_c_.pdf');
});
