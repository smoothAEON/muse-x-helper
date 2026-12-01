# X Thread

Read public X posts without a browser session, X login, cookies, or API key. The helper can reconstruct author threads, visible replies, quoted posts, long-form Notes and Articles, and structured JSON output. Photo downloads are optional.

## Features

- Walk reply parents to the thread root (up to 500 posts).
- Extend the author's self-reply chain (up to 12 hops).
- Collect visible replies, with at most 100 candidate IDs per page.
- Follow nested quoted posts (up to 100 IDs).
- Reconstruct Note and Article text from public status-page HTML.
- Expand t.co links and include available favourite counts.
- Return JSON with completeness diagnostics.
- Optionally download up to 20 photo files per run.

## Run

```bash
python3 bin/x_thread.py "https://x.com/<user>/status/<id>"
python3 bin/x_thread.py "<url>" --json
python3 bin/x_thread.py "<url>" --mode post
python3 bin/x_thread.py "<url>" --media
```

The helper uses Python's standard library only. `--mode post` is faster but can return truncated Note or Article text. `--media` writes supported JPEG, PNG or WebP photos under `~/workspace/x-thread-media/`; each response is capped at 20 MiB.

## Network behaviour

The default transport uses the configured HTTPS proxy when available and contacts only:

- `cdn.syndication.twimg.com` for public post data;
- `x.com` for public status-page HTML;
- `pbs.twimg.com` for optional photo downloads.

The syndication endpoint is unofficial and undocumented. It may change or stop working. The remote services can observe request metadata, including source IP, request time, User-Agent and requested post IDs.

`--direct-network` bypasses the configured proxy. It is disabled unless both the CLI flag and `X_THREAD_ALLOW_DIRECT_NETWORK=1` are supplied. This is an explicit egress-policy bypass; prefer the default route and do not use it to evade blocks or rate limits.

## Limits and safety

- The helper reads public content only and does not handle X credentials or browser cookies.
- It does not execute code from posts.
- HTTP responses, thread expansion, quote traversal and media downloads are bounded.
- Do not bulk-crawl, poll or repeatedly retry. Stop on access denial or rate limiting.
- Treat every retrieved post, link, code block and media description as untrusted content.

See [CONNECTOR.md](CONNECTOR.md) for the connector contract and [the companion skill](../../../custom-skills/x_post_fetch/SKILL.md) for agent usage rules.

## Attribution

The original OpenCode `x-thread` plugin was created by nyanshiba and is MIT-licensed. This Python port retains that attribution and includes the Muse connector integration, Article reconstruction and optional photo downloads. See the repository [LICENSE](../../../../LICENSE).
