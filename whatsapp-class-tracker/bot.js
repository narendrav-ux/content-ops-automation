// WhatsApp class groups -> Google Sheet
//   node bot.js --once     read new messages, update the sheet and stop (for a daily schedule)
//   node bot.js            keep running and handle messages as they arrive
//   node bot.js --groups   list your group names

const fs = require('fs');
const path = require('path');
const qrcode = require('qrcode-terminal');
const { Client, LocalAuth } = require('whatsapp-web.js');
const { norm, youtubeIds, parseTitle, fileKind, isAllowed, dateParts, safeName } = require('./lib');

const config = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.json'), 'utf8'));
const STATE = path.join(__dirname, 'state.json');
const ONCE = process.argv.includes('--once');
const LIST_GROUPS = process.argv.includes('--groups');
const MINUTE = 60 * 1000;

const seen = new Set(fs.existsSync(STATE) ? JSON.parse(fs.readFileSync(STATE, 'utf8')) : []);
function markSeen(id) {
  seen.add(id);
  fs.writeFileSync(STATE, JSON.stringify([...seen].slice(-10000)));
}

const log = (...a) => console.log(new Date().toLocaleString('en-IN'), '|', ...a);
const wait = ms => new Promise(r => setTimeout(r, ms));
const withTimeout = (promise, ms) =>
  Promise.race([promise, wait(ms).then(() => { throw new Error('timeout'); })]);

async function youtubeTitle(id) {
  try {
    const r = await fetch(`https://www.youtube.com/oembed?url=https://youtu.be/${id}&format=json`);
    return r.ok ? (await r.json()).title : null;
  } catch { return null; }
}

async function sendToSheet(payload) {
  const r = await fetch(config.webAppUrl, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain' },
    body: JSON.stringify({ ...payload, token: config.token }),
  });
  const res = JSON.parse(await r.text());
  if (!res.ok) throw new Error(`Sheet: ${res.error}`);
  return res;
}

async function fromTeacher(msg) {
  const c = await msg.getContact();
  const number = c.number || (msg.author || msg.from || '').split('@')[0];
  return isAllowed([c.name, c.pushname, c.verifiedName, c.shortName], number, config.allowedSenders);
}

async function handleMessage(msg) {
  const id = msg.id._serialized;
  if (seen.has(id)) return;
  if (!await fromTeacher(msg)) return markSeen(id);
  const { date, time, timeKey } = dateParts(msg.timestamp);

  const videos = youtubeIds(msg.body);
  for (const videoId of videos) {
    const { no, topic } = parseTitle(await youtubeTitle(videoId));
    const res = await sendToSheet({ type: 'lecture', videoId, url: `https://youtu.be/${videoId}`, lectureNo: no, topic, date, time });
    log(`Lecture ${no ?? '?'} - ${topic}:`, res.skipped || `row ${res.row}`);
  }

  if (!videos.length && msg.hasMedia && msg.type === 'document') {
    const media = await msg.downloadMedia().catch(() => null);
    const name = safeName(media?.filename || msg.body || `file-${msg.timestamp}`);
    const type = fileKind(name, config.assignmentKeywords);
    const res = await sendToSheet({
      type, date, timeKey, text: name,
      ...(media?.data ? { fileName: name, mimeType: media.mimetype, data: media.data } : {}),
    });
    log(`${name}:`, res.pending || res.skipped || `row ${res.row}`);
    if (res.pending) return;   // not marked as seen, so the next run tries again
  }
  markSeen(id);
}

const safeHandle = msg => handleMessage(msg).catch(e => log('Error:', e.message));

const client = new Client({
  authStrategy: new LocalAuth({ dataPath: path.join(__dirname, '.wwebjs_auth') }),
  puppeteer: { headless: true, ...(config.chromePath ? { executablePath: config.chromePath } : {}) },
});

async function finish(code) {
  await client.destroy().catch(() => {});
  process.exit(code);
}

async function loadGroups() {
  for (let attempt = 1; attempt <= 10; attempt++) {
    try {
      return (await withTimeout(client.getChats(), MINUTE)).filter(c => c.isGroup);
    } catch {
      log(`Chats are not ready yet (try ${attempt}/10)`);
      await wait(15000);
    }
  }
  return null;
}

const wanted = config.groups.map(norm);
let ready = false;

client.on('qr', qr => {
  console.log('On your phone: WhatsApp > Linked devices > Link a device, then scan this code.');
  qrcode.generate(qr, { small: true });
});
client.on('auth_failure', m => log('Login failed:', m));
client.on('disconnected', reason => { log('Disconnected:', reason); process.exit(1); });

client.on('ready', async () => {
  ready = true;
  const groups = await loadGroups();
  if (!groups) return finish(1);
  if (LIST_GROUPS) {
    groups.forEach(g => console.log('-', g.name));
    return finish(0);
  }

  const messages = [];
  for (const group of groups.filter(g => wanted.includes(norm(g.name)))) {
    try {
      messages.push(...await withTimeout(group.fetchMessages({ limit: config.catchUpMessages || 500 }), 3 * MINUTE));
    } catch (e) { log('Could not read a group:', e.message); }
  }
  // Lecture links first, so a file finds its lecture row already in the sheet
  const hasLink = m => youtubeIds(m.body).length > 0;
  messages.sort((a, b) => hasLink(b) - hasLink(a) || a.timestamp - b.timestamp);
  for (const m of messages) await safeHandle(m);

  if (ONCE) {
    log('Sheet is up to date.');
    return finish(0);
  }
  log('Waiting for new messages. Press Ctrl+C to stop.');
});

client.on('message', async msg => {
  if (ONCE || LIST_GROUPS) return;
  const chat = await msg.getChat();
  if (chat.isGroup && wanted.includes(norm(chat.name))) await safeHandle(msg);
});

setTimeout(() => { if (!ready) { log('WhatsApp did not open in 5 minutes.'); process.exit(1); } }, 5 * MINUTE);
if (ONCE) setTimeout(() => { log('Stopped after 30 minutes.'); process.exit(1); }, 30 * MINUTE);
client.initialize();
