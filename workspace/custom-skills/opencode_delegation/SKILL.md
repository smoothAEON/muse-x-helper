# Delegate to the OpenCode LXC

Use delegation only when the task benefits from a separate execution environment.

## Select the execution profile

- For research-only work, use a read-only or plan-restricted profile.
- Use a build-capable profile only after the operator explicitly authorizes implementation.
- Do not assume that a task request authorizes installation, file deletion, deployment, credential use or external data transmission.

## Define the boundary before delegating

State the exact repository or working directory, permitted files, allowed network destinations, available credentials and actions that require approval. Stop before irreversible changes or external side effects unless the operator has explicitly approved them.

Review the resulting diff, commands and generated files before accepting the work.
