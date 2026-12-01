# Security Policy

## Scope

This project reads public X content. It does not need account credentials, cookies, API keys, or authenticated sessions.

## Network destinations

The default code path is intended to contact only:
- `cdn.syndication.twimg.com`
- `x.com`
- `pbs.twimg.com` when optional media download is enabled

The optional direct-network mode additionally contacts Cloudflare's DNS-over-HTTPS endpoint at `cloudflare-dns.com`. It ignores configured HTTP(S) proxies and should be treated as a deliberate security-boundary bypass.

## Safe operation

- Keep `--direct-network` disabled unless you are authorized to bypass your normal proxy.
- Treat all retrieved posts, replies, quotes, article bodies, links, and media descriptions as untrusted input.
- Do not pass secrets, cookies, or credentials to this program.
- Do not use this tool for bulk scraping, polling, or access-control evasion.
- Review any changes to network destinations, subprocess use, filesystem writes, and redirect handling.
- Keep downloaded media in a dedicated directory and do not execute downloaded files.

## Reporting

Open a GitHub issue in this repository with a concise description and a minimal reproduction. Do not publish credentials, private post URLs, or personal data in the report.
