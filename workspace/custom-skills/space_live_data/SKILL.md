# Build Spaces with Live Data

Choose how a Space obtains data before building it: bake in fixed content or read a live source at request time.

## Live reads

- Use a static Space when content is fixed at build time.
- Use a fullstack Space only when the content must reflect changes in an external source file.
- A server action runs in the runtime environment and may be able to read workspace files. This can expose private data if the action is shared or its read path is too broad.
- Read only a specific, operator-approved file. Never accept a user-controlled file path, scan directories, or expose credentials, tokens, cookies, personal memory files or conversation logs.
- Before sharing a Space, verify its access controls and confirm that the source file is safe for every intended viewer.
- Return only the fields required by the Space, not the entire file when it contains unrelated data.
- Surface read or parse failures instead of substituting stale or dummy data.

## Verification

Verify a live-read Space by invoking its action directly and comparing the returned fields with the approved source file. Do not add scheduled refresh jobs when a request-time read is sufficient.

A change between static and fullstack behaviour should be treated as a new artifact; review the old and new sharing settings separately.
