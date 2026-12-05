// 2a3b: every new export in a Google Drive folder goes to YouTube, private.
// Runs inside your Google account (script.google.com) every 15 minutes: no computer needed.
// "Stones - 16x9.mp4" → "f(t) = stones". Only 16:9: 9:16 files are left alone (no Shorts).
// A video can also arrive in pieces: "Stones - 16x9.mp4.part00", "part01" … then "Stones - 16x9.mp4.parts"
// (a list: {"parts": 9, "size": 57217613}). It's uploaded once every piece is there.
// Setup: docs/youtube-upload.md, "From Google Drive".

const FOLDER = '2a3b';                             // the Drive folder to watch
const TITLE = 'f(t) = {title}';
const DESCRIPTION = 'f(t) = {title}\n\nC = 256 Hz = 2⁸\nA = 432 Hz = 2⁴ · 3³\n\nf = 2ᵃ · 3ᵇ\n\nC  1\nG  3/2\nD  3²/2³\nA  3³/2⁴\nE  3⁴/2⁶\nB  3⁵/2⁷';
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
  const all = [], it = folders.next().getFiles();
  while (it.hasNext()) all.push(it.next());
  const named = new Map(all.map(f => [f.getName(), f]));
  for (const file of all) {
    const name = file.getName();
    if (done[file.getId()]) continue;
    if (Date.now() - began > 4 * 60 * 1000) return;   // a run may last 6 minutes: leave the rest for the next one
    let match, id;
    if ((match = name.match(/^(.+) - (16x9)\.mp4$/))) {
      // a whole video: read it from Drive 8 MB at a time
      const size = file.getSize(), piece = 8 * 1024 * 1024, pieces = [];
      for (let from = 0; from < size; from += piece) pieces.push(() => readRange(file, from, Math.min(from + piece, size) - 1));
      id = send(match[1], size, pieces, name);
    } else if ((match = name.match(/^((.+) - (16x9)\.mp4)\.parts$/))) {
      // a video sent in pieces ("….mp4.part00", "part01" …) with this list file, which arrives last
      const list = JSON.parse(file.getBlob().getDataAsString());
      const parts = [...Array(list.parts)].map((_, i) => named.get(`${match[1]}.part${String(i).padStart(2, '0')}`));
      if (parts.some(p => !p) || parts.reduce((sum, p) => sum + p.getSize(), 0) !== list.size) continue;   // not all here yet
      id = send(match[2], list.size, parts.map(p => () => p.getBlob().getBytes()), match[1]);
      parts.forEach(p => p.setTrashed(true));          // the pieces aren't needed once the video is on YouTube
    } else continue;
    done[file.getId()] = id; saved.setProperty('done', JSON.stringify(done));
    console.log(`${name} → https://youtu.be/${id} (private)`);
  }
}

function readRange(file, from, to) {
  return UrlFetchApp.fetch(`https://www.googleapis.com/drive/v3/files/${file.getId()}?alt=media`,
    { headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken(), Range: `bytes=${from}-${to}` } }).getContent();
}

// YouTube's resumable upload: the video goes up piece by piece, in order (every piece but the last a
// multiple of 256 KB). `pieces` are functions that each return the next piece's bytes.
function send(title, size, pieces, name) {
  const auth = { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() };
  title = title.toLowerCase();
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
  let from = 0;
  for (const piece of pieces) {
    const bytes = piece(), to = from + bytes.length - 1;
    const sent = UrlFetchApp.fetch(session, { method: 'put', contentType: 'video/mp4', payload: bytes,
      headers: { ...auth, 'Content-Range': `bytes ${from}-${to}/${size}` }, muteHttpExceptions: true });
    const code = sent.getResponseCode();
    if (code === 200 || code === 201) return JSON.parse(sent.getContentText()).id;
    if (code !== 308) throw new Error(`Upload of ${name} failed (${code}): ${sent.getContentText()}`);
    from = to + 1;
  }
  throw new Error(`Upload of ${name} didn't finish.`);
}

// Never runs: it only tells Google which permissions the script needs (YouTube and Drive).
function permissions_() { YouTube.Channels.list('id', { mine: true }); Drive.Files.list(); }
