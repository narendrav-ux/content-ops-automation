/**
 * Google Apps Script web app: Slack event → GitHub Actions.
 * It passes on only the message address. The job reads the real message from Slack itself.
 *
 * Script Properties: SLACK_VERIFICATION_TOKEN, GITHUB_REPO, GITHUB_TOKEN
 */
const P = PropertiesService.getScriptProperties();
const text_ = (s) => ContentService.createTextOutput(s);

function doPost(e) {
  const body = JSON.parse(e.postData.contents);
  if (body.token !== P.getProperty('SLACK_VERIFICATION_TOKEN')) return text_('bad token');
  if (body.type === 'url_verification') return text_(body.challenge);

  const ev = body.event || {};
  if (ev.bot_id || ev.subtype) return text_('ignore');
  if (!ev.thread_ts || ev.thread_ts === ev.ts) return text_('ignore');
  if (!/module\s*#?\s*\d+[\s\S]*?add\s*credits?/i.test(ev.text || '')) return text_('ignore');

  // Slack can send the same event more than once
  const key = ev.channel + ':' + ev.ts;
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const cache = CacheService.getScriptCache();
    if (cache.get(key)) return text_('duplicate');
    cache.put(key, '1', 21600);
  } finally {
    lock.releaseLock();
  }

  UrlFetchApp.fetch('https://api.github.com/repos/' + P.getProperty('GITHUB_REPO') + '/dispatches', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + P.getProperty('GITHUB_TOKEN'), Accept: 'application/vnd.github+json' },
    payload: JSON.stringify({
      event_type: 'budget_request',
      client_payload: { channel: ev.channel, ts: ev.ts, thread_ts: ev.thread_ts },
    }),
    muteHttpExceptions: true,
  });
  return text_('ok');
}
