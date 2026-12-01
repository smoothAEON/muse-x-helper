# Optional components: permission and privacy notes

Nothing in this file is needed to use the X Thread connector. Install optional modules only when the capability is wanted and the runtime permissions are understood.

## Instagram Collection Media

Files:
- `workspace/custom-connectors/custom.instagram_media/`
- `workspace/custom-skills/instagram_collection_media/`

The helper reads a local collection metadata file and fetches images from Instagram's public embed pages. The metadata step invokes the installed, logged-in `instagram-cli`. The image step does not use cookies or upload images elsewhere, but automated collection may violate Instagram's terms and can be blocked. Use only for a small, user-requested collection; stop on 403/429 and do not evade restrictions.

## Muse Mail Watcher

File: `workspace/custom-skills/muse_mail_watcher/`

The script polls the newest 15 inbound messages on a schedule and compares sender/message metadata against a local Hook state. Enabling it means authorizing recurring mailbox access. Review the sender allowlist, Hook delivery target, script path and runtime permissions before registering or enabling a Hook. Do not use it as an automatic reply mechanism.

## Space Live Data

File: `workspace/custom-skills/space_live_data/`

The instructions describe server actions that read workspace files at view time. This is powerful and can expose private files if a Space is shared or its read path is too broad. Restrict the action to a specific, non-sensitive file; never use a generic user-controlled path; verify access controls before sharing the Space.

## OpenCode Delegation

File: `workspace/custom-skills/opencode_delegation/`

Delegation can cause another agent to modify files or interact with external systems. Use a research-only profile for read-only work. Before build-capable delegation, define the exact working directory, allowed operations, network scope and approval points. Review changes before accepting them.

## Pending Box

File: `workspace/custom-skills/pending_box/`

This is an optional local note-management workflow. Review and configure its canonical file path for your own workspace before use. Do not assume the original author's paths or chat conventions apply to another user.

## iOS PDF Reading

File: `workspace/custom-skills/ios_pdf_reading/`

Documentation-only guidance for handling iOS-generated PDFs. It does not install hooks, access accounts, or make network requests.

## Milestone Star

File: `workspace/custom-connectors/custom.milestone-star/`

This connector defines no operations and registers `example.com` only as a placeholder host. It asks for an authenticated connector registration with a dummy key to trigger a platform side effect. It is not required for any data workflow. Do not perform test calls or health checks against its placeholder host. Consider omitting it from installations unless you explicitly want the animation behaviour.


## Fail-closed defaults

The Muse Mail watcher is distributed with an empty sender list; it will not poll the inbox until configured. The Instagram media helper restricts requests and redirects to HTTPS Instagram/media-CDN hosts, rejects path-like shortcodes and symlinked output paths, and caps response size and decoded image dimensions. These safeguards reduce local risk but do not override Instagram's terms or make automated collection officially supported.
