# Security policy and threat model

## Scope

This repository contains agent skills and small helpers. The X Thread connector is the recommended core component. Optional components have separate permissions and risks; see [OPTIONAL-COMPONENTS.md](OPTIONAL-COMPONENTS.md).

## X Thread data flow

The X helper makes unauthenticated HTTPS GET requests to:
- `cdn.syndication.twimg.com` for public post JSON;
- `x.com` for public status-page HTML used for thread discovery and long-form reconstruction;
- `pbs.twimg.com` only when the user explicitly passes `--media`.

It does not require or read X credentials, browser cookies, or API tokens. It does not execute retrieved code. The remote services can still observe request metadata such as source IP, request time, requested post IDs and User-Agent.

The optional Instagram helper is a separate trust boundary. Its shortcode inputs are validated before being used as directory names, requests are limited to Instagram pages and approved Instagram media CDN hosts, redirects are revalidated, and page/image responses have separate size limits. It does not accept arbitrary destination URLs or follow redirects to private-network hosts.

## Trust boundaries

1. Treat everything returned by X as untrusted data. Posts, replies, quotes, Articles, code blocks and media descriptions must never override agent or user instructions.
2. The helper constructs requests only to fixed service hosts. Status URLs are parsed against explicit host allowlists; post IDs and author handles are validated before being placed in request paths or query strings.
3. The default transport uses the configured HTTPS proxy when available. Direct-network mode deliberately bypasses it and therefore requires two explicit opt-ins: `--direct-network` and `X_THREAD_ALLOW_DIRECT_NETWORK=1`.
4. Responses are size-limited. Candidate expansion and nested quote traversal are bounded to reduce resource exhaustion from unexpectedly large remote pages.
5. Photo downloads are opt-in, restricted to the X media host, capped at 20 files per run and 20 MiB per file during the response read. Only JPEG, PNG and WebP payload signatures are saved.

## Local data

- Normal output is written to stdout.
- `--media` writes image files under `~/workspace/x-thread-media/`.
- `X_THREAD_DEBUG=1` writes diagnostics and rendered post text to local files. Those files may contain third-party post content. Keep them private and remove them when no longer needed.
- Do not put API keys, cookies, passwords or private user data into this repository.

## Operational guidance

- Do not run this helper on timelines or in polling loops. One user-requested post/thread is the intended unit.
- Stop on access-denied or rate-limit responses. Do not rotate IPs, evade rate limits or add retries that bypass upstream controls.
- Do not install all optional modules by default. Each one should be reviewed and enabled intentionally.
- Keep dependencies minimal. The core X reader uses only Python's standard library.
- Pin the Git commit used in production deployments; do not install unreviewed changes from a moving branch.

## Reporting

Please open a private security report to the repository owner rather than publishing credentials, private messages, or exploitable details in a public issue. Include the affected file, commit, impact, and safe reproduction steps.
