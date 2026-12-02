// 2a3b: every new export in a Google Drive folder goes to YouTube, private.
// Runs inside your Google account (script.google.com) every 15 minutes: no computer needed.
// "Stones - 9x16.mp4" → "f(t) = Stones"; a 9:16 video under 3 minutes becomes a Short by itself.
// Setup: docs/youtube-upload.md, "From Google Drive".

const FOLDER = '2a3b YouTube';                     // the Drive folder to watch
const TITLE = 'f(t) = {title}';
const DESCRIPTION = '{title}, drawn as math and played on a piano in pure Pythagorean tuning: C = 256 Hz, '
  + 'A = 432 Hz, and every note is 2ᵃ·3ᵇ Hz.\n\nEach line is one part of the song. Time runs across, frequency '
  + 'goes up, and each note\'s color comes from mapping the range of hearing onto the spectrum of light.\n\n'
  + 'Try it with any MIDI file: https://kii-rin.github.io/2a3b/';
const TAGS = ['2a3b', 'Pythagorean tuning', '432 Hz', 'music visualization', 'math', 'piano'];

// Run this once: it uploads what's there now and checks again every 15 minutes.
function start() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('uploadNew').timeBased().everyMinutes(15).create();
  uploadNew();
}

function uploadNew() {
  const began = Date.now(), saved = PropertiesService.getScriptProperties();
  const done = JSON.parse(saved.getProperty('done') || '{}');      // Drive file id → YouTube video id
  const folders = DriveApp.getFoldersByName(FOLDER);
  if (!folders.hasNext()) throw new Error(`No Drive folder named "${FOLDER}".`);
  const files = folders.next().getFiles();
  while (files.hasNext()) {
    const file = files.next(), name = file.getName(), match = name.match(/^(.+) - (16x9|9x16)\.mp4$/);
    if (!match || done[file.getId()]) continue;
    if (Date.now() - began > 4 * 60 * 1000) return;   // a run may last 6 minutes: leave the rest for the next one
    const id = upload(file, match[1]);
    done[file.getId()] = id; saved.setProperty('done', JSON.stringify(done));
    console.log(`${name} → https://youtu.be/${id} (private)`);
  }
}

// YouTube's resumable upload, 8 MB at a time, read straight from Drive (big videos don't fit in one piece)
function upload(file, title) {
  const token = ScriptApp.getOAuthToken(), size = file.getSize(), auth = { Authorization: 'Bearer ' + token };
  const video = {
    snippet: { title: TITLE.replace('{title}', title), description: DESCRIPTION.replaceAll('{title}', title),
               tags: TAGS, categoryId: '10' },
    status: { privacyStatus: 'private', selfDeclaredMadeForKids: false },
  };
  const begin = UrlFetchApp.fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', {
    method: 'post', contentType: 'application/json; charset=UTF-8', payload: JSON.stringify(video),
    headers: { ...auth, 'X-Upload-Content-Length': String(size), 'X-Upload-Content-Type': 'video/mp4' },
  });
  const headers = begin.getAllHeaders(), session = headers.Location || headers.location;
  const piece = 8 * 1024 * 1024;
  for (let from = 0; from < size; from += piece) {
    const to = Math.min(from + piece, size) - 1;
    const bytes = UrlFetchApp.fetch(`https://www.googleapis.com/drive/v3/files/${file.getId()}?alt=media`,
      { headers: { ...auth, Range: `bytes=${from}-${to}` } }).getContent();
    const sent = UrlFetchApp.fetch(session, { method: 'put', contentType: 'video/mp4', payload: bytes,
      headers: { ...auth, 'Content-Range': `bytes ${from}-${to}/${size}` }, muteHttpExceptions: true });
    const code = sent.getResponseCode();
    if (code === 200 || code === 201) return JSON.parse(sent.getContentText()).id;
    if (code !== 308) throw new Error(`Upload of ${file.getName()} failed (${code}): ${sent.getContentText()}`);
  }
  throw new Error(`Upload of ${file.getName()} didn't finish.`);
}

// Never runs: it only tells Google which permissions the script needs (YouTube and Drive).
function permissions_() { YouTube.Channels.list('id', { mine: true }); Drive.Files.list(); }
