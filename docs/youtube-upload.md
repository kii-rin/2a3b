# Uploading to YouTube from the command line

`tools/youtube.py` uploads exported videos (`Title - 16x9.mp4`) with a title,
description and tags, and remembers what it uploaded so nothing goes up twice. It runs on your own
computer, signed in to your channel.

## One-time setup (about 10 minutes)

1. Go to **console.cloud.google.com** and create a project, for example "2a3b".
2. **APIs & Services → Library:** find **YouTube Data API v3** and click **Enable**.
3. **Google Auth Platform** (also called "OAuth consent screen"):
   - App name: `2a3b`. User support email and contact email: yours.
   - Audience: **External**.
   - Under **Test users**, add the Google account that owns your YouTube channel.
4. **Clients → Create client:** application type **Desktop app**, then **Create**.
   Download the JSON file and save it as `~/.2a3b/client_secret.json`. Keep it private: it's a key to
   your project, so never put it in the repo.
5. Install the libraries:
   ```
   pip3 install google-api-python-client google-auth-oauthlib
   ```
6. Sign in once:
   ```
   python3 tools/youtube.py setup
   ```
   A browser opens. Choose your channel's account. Google warns that it **hasn't verified this app**;
   that's expected for your own project, so click **Continue**, then allow access. The tool prints your
   channel's name when it's done.

Google signs you out of apps in **Testing** after 7 days. To avoid signing in again every week, open
**Google Auth Platform → Audience** and click **Publish app**. That doesn't make anything public; it only
keeps your sign-in working.

## Using it

```
python3 tools/youtube.py list ~/Videos/2a3b                  what's in the folder, and what's already uploaded
python3 tools/youtube.py upload ~/Videos/2a3b stones          the video of Stones
python3 tools/youtube.py upload ~/Videos/2a3b --all           everything not uploaded yet
python3 tools/youtube.py upload ~/Videos/2a3b --all --dry-run  show what would happen, upload nothing
```

- A song name can be part of the title, ignoring case ("elise" finds "Für Elise").
- Only 16:9. There are no Shorts: most songs are copyrighted, and YouTube blocks any claimed Short of
  1–3 minutes, while a longer video with a claim usually stays up (the owner gets any ad money).
- Uploads are recorded in `.youtube.json` inside the folder.

## Title, description and tags

They come from `~/.2a3b/youtube.json`, which the tool creates with defaults the first time. Edit it to
change them; `{title}` becomes the song's title. The default (the same in the Drive script):

```
Title:        f(t) = Title

Description:  f(t) = Title

              C = 256 Hz = 2⁸
              A = 432 Hz = 2⁴ · 3³

              f = 2ᵃ · 3ᵇ

              C  1
              G  3/2
              D  3²/2³
              A  3³/2⁴
              E  3⁴/2⁶
              B  3⁵/2⁷
```

## Why videos arrive private

YouTube keeps every video uploaded through an unverified API project **private** until the project
passes YouTube's audit. Open each video in YouTube Studio and set it to **Public**. To lift this, apply
for the audit in the Google Cloud console.

Google allows 100 uploads a day per project by default. If a limit is ever reached, the tool stops and
says so; run the same command the next day and it continues where it left off.

---

# From Google Drive, with no computer (simplest)

`tools/youtube-from-drive.gs` runs inside your Google account. Every 15 minutes it uploads new exports
from a Drive folder to YouTube, private, titled from the file name. Nothing to install.

1. In Google Drive, make a folder named **2a3b**.
   Tip: with **Google Drive for desktop**, that folder also appears on your computer, so you can pick it
   in the app's **Folder…** export and videos go straight to Drive.
2. Open **script.google.com** and click **New project**. Name it "2a3b uploader".
3. Delete the sample code, and paste in all of `tools/youtube-from-drive.gs`. Click **Save**.
4. On the left, next to **Services**, click **+**. Add **YouTube Data API v3**, then click **+** again
   and add **Drive API**.
5. At the top, choose the function **start** and click **Run**. Google asks for permission:
   - choose the Google account that owns your YouTube channel;
   - "Google hasn't verified this app" is expected for your own script: click **Advanced**, then
     **Go to 2a3b uploader**;
   - click **Allow**.

That's it. It uploads what's in the folder now, and checks again every 15 minutes. To see what it did,
open **Executions** on the left: each upload is listed with its YouTube link.

Large videos can also arrive in pieces: `Title - 16x9.mp4.part01`, `.part02`, … plus a list
`Title - 16x9.mp4.parts` (`{"parts": N, "size": bytes}`). The script waits until every piece is there,
uploads them as one video, then moves the pieces to the trash.

Before the first run, open **Project Settings** (the gear), tick **Show "appsscript.json" manifest file**,
and set its `oauthScopes` to `youtube.upload`, `youtube`, `drive`, `script.external_request` and
`script.scriptapp` (all under `https://www.googleapis.com/auth/`). Without them YouTube answers 403
"insufficient authentication scopes".

To change the title, description or tags, edit the lines at the top of the script and click **Save**.
To stop it, open **Triggers** (the clock icon) and delete the trigger.
