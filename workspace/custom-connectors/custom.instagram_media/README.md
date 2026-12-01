# Instagram Collection Media

This optional helper downloads small image copies from posts in a selected Instagram saved collection. It is independent of the X Thread connector.

## Components and data flow

1. The metadata step invokes the locally installed instagram-cli saved-posts command. It reads the specified collection through the connected Instagram account.
2. fetch_collection.py writes local metadata to ~/workspace/instagram/muse-collection.json.
3. instagram_media.py fetches public embed pages and image URLs without login cookies.
4. Small JPEG copies and a manifest are written under ~/workspace/instagram/media/.

The metadata file can contain post IDs, permalinks, usernames and captions. Keep it local and do not commit it.

## Install dependencies

From the repository root:

~~~bash
python -m pip install -r requirements-instagram.txt
~~~

The X Thread helper does not require these packages. The separate instagram-cli executable is not included in this repository and must be installed and trusted independently.

## Commands

~~~bash
python3 bin/fetch_collection.py --account-id <id> --collection-id <id>
python3 bin/instagram_media.py tops
python3 bin/instagram_media.py children <shortcode> [more...]
python3 bin/instagram_media.py one <permalink-or-shortcode> [--children]
~~~

The tops workflow fetches one representative image per collection item. The children command fetches all carousel images for explicitly supplied shortcodes. Images are downscaled to a 640-pixel long edge. Reels are represented by poster images; video is not downloaded.

## Security and operational limits

- Shortcodes are validated before use in filesystem paths. Symlinked post directories and output files are rejected.
- Requests must use HTTPS and an allowlisted Instagram or media-CDN hostname. Redirects are not followed automatically; each target is validated before another request is made.
- Each response is streamed and capped at 25 MiB. Images larger than 30 million pixels are rejected before resizing.
- The image-fetch stage uses no login cookies or browser profile. The metadata step separately uses the locally installed, logged-in instagram-cli.
- Automated collection may be restricted or prohibited by Instagram's current terms. Check those terms and applicable law before use. This code does not claim that the workflow is officially supported.
- Stop on HTTP 403 or 429. Do not rotate addresses, evade restrictions or retry in a loop.
- This helper depends on undocumented Instagram page structure and can break without notice.
- Keep collection metadata, manifests and downloaded images private. Do not publish or redistribute downloaded images unless rights and platform terms permit it.
