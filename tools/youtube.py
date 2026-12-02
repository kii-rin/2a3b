#!/usr/bin/env python3
"""Upload 2a3b exports to YouTube.

  python3 tools/youtube.py setup                    sign in to your channel (once)
  python3 tools/youtube.py list FOLDER              the videos in FOLDER, and which are already on YouTube
  python3 tools/youtube.py upload FOLDER SONG...    upload those songs (both shapes unless --shape)
  python3 tools/youtube.py upload FOLDER --all      upload everything not uploaded yet

Options for upload:
  --shape 16x9 | 9x16 | both     which videos (default both; 9:16 under 3 minutes becomes a Short)
  --privacy private | unlisted | public    (default private)
  --dry-run                      show what would be uploaded, upload nothing

Videos are found by the export names "Title - 16x9.mp4" and "Title - 9x16.mp4". SONG matches a title
ignoring case and can be part of it ("stones", "elise"). Every upload is recorded in FOLDER/.youtube.json,
so nothing is uploaded twice.

Titles, descriptions and tags come from ~/.2a3b/youtube.json, made with defaults on first use: edit it to
change them. {title} is replaced by the song's title.

Setup needs a Google Cloud project with the YouTube Data API: see docs/youtube-upload.md.
Needs: pip3 install google-api-python-client google-auth-oauthlib
"""
import argparse, datetime, json, pathlib, re, sys

HOME = pathlib.Path.home() / '.2a3b'
SECRET, TOKEN, TEXTS = HOME / 'client_secret.json', HOME / 'youtube-token.json', HOME / 'youtube.json'
SCOPES = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube.readonly']
SHAPES = ('16x9', '9x16')
DEFAULT_TEXTS = {
    'title': 'f(t) = {title}',
    'description': (
        '{title}, drawn as math and played on a piano in pure Pythagorean tuning: C = 256 Hz, A = 432 Hz, '
        'and every note is 2ᵃ·3ᵇ Hz.\n\n'
        'Each line is one part of the song. Time runs across, frequency goes up, and each note\'s color '
        'comes from mapping the range of hearing onto the spectrum of light.\n\n'
        'Try it with any MIDI file: https://kii-rin.github.io/2a3b/'),
    'tags': ['2a3b', 'Pythagorean tuning', '432 Hz', 'music visualization', 'math', 'piano'],
    'category': '10',              # Music
}


def texts():
    HOME.mkdir(exist_ok=True)
    if not TEXTS.exists():
        TEXTS.write_text(json.dumps(DEFAULT_TEXTS, indent=2, ensure_ascii=False) + '\n')
        print(f'Made {TEXTS} with the default title, description and tags. Edit it to change them.')
    return {**DEFAULT_TEXTS, **json.loads(TEXTS.read_text())}


def videos(folder):
    """{title: {shape: path}} for every export in the folder"""
    found = {}
    for f in sorted(folder.glob('*.mp4')):
        m = re.fullmatch(r'(.+) - (16x9|9x16)\.mp4', f.name)
        if m: found.setdefault(m[1], {})[m[2]] = f
    return found


def record(folder):
    path = folder / '.youtube.json'
    return path, (json.loads(path.read_text()) if path.exists() else {})


def youtube():
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        sys.exit('Missing libraries: pip3 install google-api-python-client google-auth-oauthlib')
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.expired and creds.refresh_token:
        try: creds.refresh(Request())
        except Exception: creds = None             # expired sign-in: sign in again below
    if not creds or not creds.valid:
        if not SECRET.exists():
            sys.exit(f'No {SECRET}. Follow docs/youtube-upload.md to create it, then run: setup')
        creds = InstalledAppFlow.from_client_secrets_file(str(SECRET), SCOPES).run_local_server(port=0)
        HOME.mkdir(exist_ok=True); TOKEN.write_text(creds.to_json()); TOKEN.chmod(0o600)
    return build('youtube', 'v3', credentials=creds)


def setup(_):
    yt = youtube()
    channel = yt.channels().list(part='snippet', mine=True).execute()['items'][0]['snippet']['title']
    texts()
    print(f'Signed in. Uploads will go to the channel "{channel}".')


def list_videos(args):
    folder = pathlib.Path(args.folder).expanduser()
    _, done = record(folder)
    found = videos(folder)
    if not found: sys.exit(f'No exported videos ("Title - 16x9.mp4" / "Title - 9x16.mp4") in {folder}')
    for title, shapes in found.items():
        state = ', '.join(f'{s}: ' + (f"on YouTube ({done[p.name]['privacy']}) {done[p.name]['url']}" if p.name in done else 'not uploaded')
                          for s, p in shapes.items())
        print(f'{title}  —  {state}')


def upload(args):
    folder = pathlib.Path(args.folder).expanduser()
    found = videos(folder)
    if not found: sys.exit(f'No exported videos ("Title - 16x9.mp4" / "Title - 9x16.mp4") in {folder}')
    if args.all: titles = list(found)
    else:
        if not args.songs: sys.exit('Name the songs to upload, or use --all.')
        titles = []
        for want in args.songs:
            hits = [t for t in found if t.lower() == want.lower()] or [t for t in found if want.lower() in t.lower()]
            if len(hits) != 1:
                sys.exit(f'"{want}" matches {"nothing" if not hits else "more than one: " + ", ".join(hits)}. '
                         f'Videos here: {", ".join(found)}')
            titles.append(hits[0])
    shapes = SHAPES if args.shape == 'both' else (args.shape,)
    record_path, done = record(folder)
    todo = [(t, s, found[t][s]) for t in titles for s in shapes if s in found[t] and found[t][s].name not in done]
    skipped = [found[t][s].name for t in titles for s in shapes if s in found[t] and found[t][s].name in done]
    missing = [] if args.all else [f'{t} - {s}.mp4' for t in titles for s in shapes if s not in found[t]]
    for name in skipped: print(f'Already on YouTube: {name} → {done[name]["url"]}')
    for name in missing: print(f'Not in the folder: {name}')
    if not todo: return print('Nothing to upload.')
    t = texts()
    for title, shape, path in todo:
        body = {'snippet': {'title': t['title'].format(title=title)[:100],
                            'description': t['description'].format(title=title)[:5000],
                            'tags': t['tags'], 'categoryId': t['category']},
                'status': {'privacyStatus': args.privacy, 'selfDeclaredMadeForKids': False}}
        size = path.stat().st_size / 1e6
        if args.dry_run:
            print(f'Would upload {path.name} ({size:.0f} MB) as "{body["snippet"]["title"]}", {args.privacy}'); continue
        from googleapiclient.http import MediaFileUpload
        yt = youtube()
        request = yt.videos().insert(part='snippet,status', body=body,
                                     media_body=MediaFileUpload(str(path), mimetype='video/mp4', chunksize=8 << 20, resumable=True))
        print(f'Uploading {path.name} ({size:.0f} MB)…', flush=True)
        response = None
        try:
            while response is None:
                status, response = request.next_chunk()
                if status: print(f'  {int(status.progress() * 100)}%', flush=True)
        except Exception as err:                       # a daily limit stops the run; the rest go next time
            if 'quota' in str(err).lower() or 'uploadLimitExceeded' in str(err):
                left = len(todo) - todo.index((title, shape, path))
                return print(f'YouTube\'s daily upload limit is reached. {left} video(s) left: run the same command '
                             'again tomorrow (limits reset at midnight Pacific time).')
            raise
        url = f'https://youtu.be/{response["id"]}'
        privacy = response['status']['privacyStatus']
        done[path.name] = {'id': response['id'], 'url': url, 'privacy': privacy,
                           'uploaded': datetime.datetime.now().isoformat(timespec='seconds')}
        record_path.write_text(json.dumps(done, indent=2, ensure_ascii=False) + '\n')
        print(f'Done: {url} ({privacy})')
        if privacy != args.privacy:
            print('  YouTube kept it private: uploads from unverified API projects stay private until the project '
                  'passes YouTube\'s audit. Set it to Public in YouTube Studio.')


def main():
    p = argparse.ArgumentParser(description='Upload 2a3b exports to YouTube.', epilog='See the top of this file for details.')
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('setup', help='sign in to your channel (once)').set_defaults(run=setup)
    l = sub.add_parser('list', help='videos in a folder and their upload state'); l.add_argument('folder'); l.set_defaults(run=list_videos)
    u = sub.add_parser('upload', help='upload songs from a folder')
    u.add_argument('folder'); u.add_argument('songs', nargs='*')
    u.add_argument('--all', action='store_true'); u.add_argument('--shape', choices=('16x9', '9x16', 'both'), default='both')
    u.add_argument('--privacy', choices=('private', 'unlisted', 'public'), default='private')
    u.add_argument('--dry-run', action='store_true'); u.set_defaults(run=upload)
    args = p.parse_args(); args.run(args)


if __name__ == '__main__':
    main()
