# ondevice-lab

Claude Code plugin that takes PyTorch models to Core ML on a Mac, by Stephano Portella.

## Layout
- `.claude-plugin/marketplace.json`: marketplace that lists the plugin in this repository.
- `plugins/<name>/`: one plugin per folder, each with its own `.claude-plugin/plugin.json`, README and LICENSE.
- `tests/`: pytest checks for the manifests, skills, server and tools.
- `evals/`: evaluation cases and results.
- `examples/`: example models and their reports.
- `docs/`: the guide.

Tests, evals and examples live outside the plugin folders, so they are not shipped to users.

## Conventions
- Small commits in English, following Conventional Commits.
- Python 3.12+ for tests and tooling; Swift 6 for Apple code.
- Every skill and tool is covered by tests. A change is not done until `pytest` passes.
- Never commit secrets, tokens, keys (.p8, .pem) or personal paths.
- Bump `version` in a plugin's `plugin.json` with every release.
- README text is clear and direct, without marketing language.

## Checks
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
claude plugin validate .
claude plugin validate ./plugins/ondevice-lab --profile directory
```
