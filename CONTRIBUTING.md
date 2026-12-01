# Contributing

## Before changing code

- Keep the core X helper independent of third-party Python dependencies.
- Preserve the upstream MIT license notice in redistributed copies.
- Treat remote response data as untrusted input.
- Do not add credential collection, cookie handling, bulk scraping, polling, telemetry, or automatic uploads without explicit design review.
- Do not add personal memory files, conversation exports, residential IP observations, tokens, cookies, or local environment details.

## Checks

Run the offline test suite and bytecode compilation:

```bash
python -m unittest discover -s tests -v
python -m compileall -q workspace/custom-connectors/custom.x_thread/bin
```

Tests must not require real X or Instagram requests, personal accounts, or credentials. Optional integrations should be tested with mocked HTTP responses and must validate destination hosts, redirects, local paths and response sizes.

## Pull requests

Describe:
- the feature or bug being changed;
- network hosts contacted;
- files read and written;
- whether new credentials or permissions are required;
- how the change was tested.

Avoid unrelated formatting churn in the large thread-reconstruction implementation.
