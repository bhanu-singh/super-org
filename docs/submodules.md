# Git submodules

Pinned upstream dependencies (see [.gitmodules](../.gitmodules)):

| Path           | Upstream |
|----------------|----------|
| `paperclip/`   | <https://github.com/paperclipai/paperclip.git> |
| `hermes-agent/`| <https://github.com/NousResearch/hermes-agent.git> |

Initialize and update:

```bash
git submodule update --init --recursive
```

For reproducible builds, record the exact commit or tag in release notes and prefer
annotated tags on submodule updates.
