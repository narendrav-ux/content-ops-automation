// Pure helpers, kept apart from WhatsApp so they can be tested.

const TIME_ZONE = 'Asia/Kolkata';
const YOUTUBE = /(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:\S*&)?v=|live\/|shorts\/))([A-Za-z0-9_-]{11})/g;

// Names are compared without spaces, capitals or WhatsApp's leading "~"
const norm = s => String(s || '').replace(/\s+/g, '').replace(/^~/, '').toLowerCase();

const youtubeIds = text => [...new Set([...String(text || '').matchAll(YOUTUBE)].map(m => m[1]))];

// "Lecture 31 - Functions Part 5" -> { no: 31, topic: "Functions Part 5" }
function parseTitle(title) {
  const text = (title || 'Unknown topic').trim();
  const m = text.match(/lecture\s*(\d+)\s*[-:–|]?\s*(.*)/i);
  return m ? { no: Number(m[1]), topic: m[2].trim() || text } : { no: null, topic: text };
}

// PDFs and files named like an assignment are assignments. Everything else is class notes.
function fileKind(name, keywords = []) {
  const f = String(name || '').trim().toLowerCase();
  if (!f) return null;
  return f.endsWith('.pdf') || keywords.some(k => f.includes(k.toLowerCase())) ? 'assignment' : 'notes';
}

function isAllowed(names, number, allowed) {
  const digits = String(number || '').replace(/\D/g, '');
  return allowed.some(a => {
    const d = String(a).replace(/\D/g, '');
    return names.some(n => n && norm(n) === norm(a)) || (d.length >= 10 && digits.endsWith(d.slice(-10)));
  });
}

function dateParts(timestamp) {
  const d = new Date(timestamp * 1000);
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', {
    timeZone: TIME_ZONE, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).formatToParts(d).map(x => [x.type, x.value]));
  return {
    date: d.toLocaleDateString('en-GB', { timeZone: TIME_ZONE, day: '2-digit', month: 'short', year: 'numeric' }),
    time: d.toLocaleTimeString('en-US', { timeZone: TIME_ZONE, hour: '2-digit', minute: '2-digit', hour12: true }),
    timeKey: Number(p.year + p.month + p.day + p.hour + p.minute),   // 202610162326, easy to compare
  };
}

const safeName = s => String(s).replace(/[\\/:*?"<>|]/g, '_').trim();

module.exports = { norm, youtubeIds, parseTitle, fileKind, isAllowed, dateParts, safeName };
