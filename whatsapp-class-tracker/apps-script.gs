// Paste into the sheet: Extensions > Apps Script. Deploy as a web app.
// Save a long random TOKEN in Project Settings > Script Properties, and the same value in config.json.
// Sheet columns: Lecture No. | Topic | Date | Time | Class link | Assignment | Class notes | Done?

const SHEET_NAME = 'Lectures';
const COL = { link: 5, assignment: 6, notes: 7, done: 8 };
const DRIVE_FOLDER = { assignment: 'Class Assignments', notes: 'Class Notes' };

// Run once in the editor to allow access to Google Drive
function authorizeDrive() {
  DriveApp.getRootFolder();
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const d = JSON.parse(e.postData.contents);
    const token = PropertiesService.getScriptProperties().getProperty('TOKEN');
    if (!token || d.token !== token) return reply_({ ok: false, error: 'bad token' });
    const sheet = SpreadsheetApp.getActive().getSheetByName(SHEET_NAME);
    if (d.type === 'lecture') return reply_(addLecture_(sheet, d));
    if (DRIVE_FOLDER[d.type]) return reply_(addFile_(sheet, d));
    return reply_({ ok: false, error: 'unknown type' });
  } catch (err) {
    return reply_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function reply_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function addLecture_(sheet, d) {
  const last = sheet.getLastRow();
  if (last >= 2 && sheet.getRange(2, COL.link, last - 1, 1).getFormulas().join('\n').includes(d.videoId)) {
    return { ok: true, skipped: 'already in sheet' };
  }
  const row = last + 1;
  sheet.getRange(row, 3, 1, 2).setNumberFormat('@');   // keep date and time as text
  sheet.getRange(row, 1, 1, 4).setValues([['Lecture ' + (d.lectureNo || '?'), d.topic, d.date, d.time]]);
  sheet.getRange(row, COL.link).setFormula('=HYPERLINK("' + d.url + '",B' + row + ')');
  sheet.getRange(row, COL.done).insertCheckboxes();
  return { ok: true, row: row };
}

// ("16 Oct 2026", "11:26 PM") -> 202610162326
function timeKey_(date, time) {
  const d = String(date).trim().match(/^(\d{1,2}) ([A-Za-z]{3})[a-z]* (\d{4})$/);
  const t = String(time).trim().match(/^(\d{1,2}):(\d{2})\s*([AP])M$/i);
  const month = d ? 'janfebmaraprmayjunjulaugsepoctnovdec'.indexOf(d[2].toLowerCase()) / 3 + 1 : 0;
  if (!t || month < 1 || month % 1) return null;
  const hour = Number(t[1]) % 12 + (t[3].toUpperCase() === 'P' ? 12 : 0);
  return (((Number(d[3]) * 100 + month) * 100 + Number(d[1])) * 100 + hour) * 100 + Number(t[2]);
}

// The recording is always posted after the class file,
// so the first lecture posted after the file is the one it belongs to.
function lectureIndex_(rows, fileTimeKey) {
  let best = -1, bestKey = Infinity;
  rows.forEach((r, i) => {
    const key = timeKey_(r[2], r[3]);
    if (key && key >= fileTimeKey && key < bestKey) { best = i; bestKey = key; }
  });
  return best;
}

function addFile_(sheet, d) {
  const last = sheet.getLastRow();
  const rows = last < 2 ? [] : sheet.getRange(2, 1, last - 1, 4).getDisplayValues();
  const index = lectureIndex_(rows, d.timeKey);
  if (index === -1) return { ok: true, pending: 'recording not posted yet' };

  const cell = sheet.getRange(index + 2, COL[d.type]);
  const rich = cell.getRichTextValue();
  const old = rich ? rich.getText() : '';
  if (old.split('\n').includes(d.text)) return { ok: true, skipped: 'already in sheet' };

  const text = old ? old + '\n' + d.text : d.text;
  const value = SpreadsheetApp.newRichTextValue().setText(text);
  if (rich) rich.getRuns().filter(r => r.getLinkUrl()).forEach(r => value.setLinkUrl(r.getStartIndex(), r.getEndIndex(), r.getLinkUrl()));
  if (d.data) value.setLinkUrl(text.length - d.text.length, text.length, saveFile_(d));
  cell.setRichTextValue(value.build());
  return { ok: true, row: index + 2 };
}

function saveFile_(d) {
  const folders = DriveApp.getFoldersByName(DRIVE_FOLDER[d.type]);
  const folder = folders.hasNext() ? folders.next() : DriveApp.createFolder(DRIVE_FOLDER[d.type]);
  const same = folder.getFilesByName(d.fileName);
  if (same.hasNext()) return same.next().getUrl();
  return folder.createFile(Utilities.newBlob(Utilities.base64Decode(d.data), d.mimeType, d.fileName)).getUrl();
}
