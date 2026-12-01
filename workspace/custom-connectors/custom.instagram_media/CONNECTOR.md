# Instagram Collection Media

## Overview

This optional connector fetches image files for posts listed in a local Instagram saved-collection metadata file. It is separate from the X Thread connector and is not required by any other repository feature.

The metadata refresh uses the runtime's installed `instagram-cli saved-posts` command and therefore accesses the connected Instagram account. The image-fetch stage uses public embed pages without sending login credentials or an explicitly supplied login cookie.

## Data and permissions

- Input metadata: `~/workspace/instagram/muse-collection.json`.
- Image output: `~/workspace/instagram/media/<shortcode>/`.
- Manifest: `~/workspace/instagram/media/manifest.json`.
- Collection metadata can contain account-related post identifiers, permalinks, usernames and captions. Keep it outside version control.
- Run this workflow only on explicit operator request. Do not register a recurring poller for it.
- Instagram may prohibit automated collection under its terms. Confirm that the intended use is permitted.

## Route

The image helper requests `https://www.instagram.com/p/{shortcode}/embed/captioned/` without login cookies and parses embedded media URLs. It downloads representative images or carousel children, then stores small JPEG copies with a 640-pixel long edge.

Signed CDN URLs can expire, so parsing and downloading happen in the same run. Requests are serialized through one session. On HTTP 403 or 429, the helper stops immediately; do not retry or evade the restriction.

## Commands

Refresh metadata using the local Instagram connector:

```bash
python3 bin/fetch_collection.py --account-id <id> --collection-id <id>
```

Fetch one representative image per post:

```bash
python3 bin/instagram_media.py tops
```

Fetch all carousel children for selected posts:

```bash
python3 bin/instagram_media.py children <shortcode> [more...]
```

Fetch one post by permalink or shortcode:

```bash
python3 bin/instagram_media.py one <permalink-or-shortcode> [--children]
```

## Output and limits

- Images are written to `~/workspace/instagram/media/<shortcode>/<index>-small.jpg`.
- The manifest records the permalink, available metadata, saved files and any child-count mismatch.
- Existing images are skipped on later runs.
- Reels are represented by their poster image; video is not downloaded.
- A missing or incomplete embed response is reported; do not infer unseen post content from captions alone.

## Failure handling

- HTTP 403 or 429: stop and report the restriction. Do not retry in a loop.
- Missing media: report it without substituting unrelated images.
- This helper depends on undocumented Instagram page structure and can break when the service changes.


## Security controls

- Shortcodes are validated before they are used in filesystem paths. Symlinked post directories and output files are rejected.
- Network requests must use HTTPS and an explicit allowlist of Instagram and media-CDN hostnames. Redirects are disabled in the HTTP client and each redirect target is validated before another request is made.
- Response bodies are streamed and capped at 25 MiB; decoded images are capped at 30 million pixels.
- The helper uses no Instagram login cookies or browser profile for image retrieval. The separate instagram-cli metadata command is an external dependency and should be installed and trusted independently.
- Automated collection may be restricted by Instagram's terms. Stop on 403/429; do not rotate proxies or evade rate limits.
