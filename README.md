# ondevice-lab

A Claude Code plugin by Stephano Portella that takes a PyTorch model to Core ML on your Mac. It converts the model, makes smaller variants, checks their numbers against PyTorch, measures size and speed on each compute unit, recommends one variant and writes a Swift 6 wrapper for your app. Everything runs on your own machine. See the [plugin README](plugins/ondevice-lab/README.md) and the [guide](docs/ondevice-lab.md).

## Install

```
/plugin marketplace add iostephano/ondevice-lab
/plugin install ondevice-lab@ondevice-lab
```

The plugin needs a Python environment with torch and coremltools of your own. The [guide](docs/ondevice-lab.md) shows how to create it and point the plugin at it. Then run `/ondevice-lab:check-env`.

## Repository layout

- `plugins/ondevice-lab/`: the plugin. This is what gets installed.
- `docs/`: the guide, which does not belong in the plugin folder.
- `examples/`: two small models and the reports the plugin produced for them.
- `evals/`: evaluation cases, a runner and recorded results.
- `tests/`: contract and unit tests for the manifests, the skills, the server and the tools.

## Development

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
claude plugin validate .
claude plugin validate ./plugins/ondevice-lab --profile directory
```

Set `ONDEVICE_LAB_TEST_ML_PYTHON` to the Python of an environment with torch and coremltools to also run the conversion tests. CI runs the same checks, plus a gitleaks scan, on every push and pull request.

## Privacy

The plugin collects and sends no data of its own. See [PRIVACY.md](PRIVACY.md).

## License

MIT. See [LICENSE](LICENSE).
