# Instagram Collection Media

An optional helper that downloads small image copies from posts in a selected Instagram saved collection.

## Components and data flow

The workflow has two separate stages:

1. **Collection metadata:** `fetch_collection.py` invokes the locally installed `instagram-cli saved-posts` command. This uses the connected Instagram account to read the specified account and collection. The account and collection IDs are supplied as arguments and are not stored in this repository.
2. **Image retrieval:** `instagram_media.py` reads the local metadata file and requests public Instagram embed pages and their image URLs. This stage does not require login cookies or an API key.

The metadata file can contain saved-post IDs, permalinks, usernames and captions. Keep it local and do not commit it.

## Dependencies

The image helper uses the third-party Python packages `requests` and `Pillow`. Install them in an isolated environment before running the script. The X Thread helper does not depend on these packages.

## Usage

```bash
# Stage 1: refresh metadata from a selected saved collection
python3 bin/fetch_collection.py --account-id <id> --collection-id <id>

# Stage 2: download one representative image per post
python3 bin/instagram_media.py tops

# Download every carousel child for selected posts
python3 bin/instagram_media.py children <shortcode> [more...]

# Fetch one post
python3 bin/instagram_media.py one <permalink-or-shortcode> [--children]
```

The metadata output defaults to `~/workspace/instagram/muse-collection.json`. Images and the manifest are stored under `~/workspace/instagram/media/`. Images are downscaled to a 640-pixel long edge. Existing files are reused.

## Operational and policy limits

- Run only when the operator specifically requests a collection refresh or image fetch. Do not install a scheduled poller for this helper.
- Instagram's terms and automated-access controls may restrict or prohibit automated collection. Use only where permitted.
- Stop immediately on HTTP 403 or 429. Do not rotate addresses, evade restrictions or retry in a loop.
- The route depends on undocumented embed-page structure and may stop working without notice.
- Do not publish, share or redistribute downloaded images unless the rights and platform terms permit it.

See [CONNECTOR.md](CONNECTOR.md) for runtime details.
