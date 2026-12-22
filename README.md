# ondevice-lab

Take a PyTorch model to an iOS or macOS app with Core ML, from Claude Code. ondevice-lab converts the model, makes smaller variants, checks that their numbers still match PyTorch, measures size and latency on your Mac, recommends one variant and writes the Swift 6 code that loads and runs it. Everything runs on your own machine.

It is for iOS and macOS developers who have a PyTorch model and want to know which Core ML variant is safe to ship. This is an early version (0.1). It supports Core ML with PyTorch models only. Support for Core AI is planned for a later version.

## Requirements

- A Mac with Apple silicon, Xcode and [Claude Code](https://code.claude.com/docs/en/overview).
- [uv](https://docs.astral.sh/uv/), which starts the plugin's local server.
- A Python environment of your own with torch, coremltools, numpy and scikit-learn. The setup below creates one.

## Install

Inside Claude Code:

```
/plugin marketplace add iostephano/ondevice-lab
/plugin install ondevice-lab@ondevice-lab
```

From a terminal, the same steps are `claude plugin marketplace add iostephano/ondevice-lab` and `claude plugin install ondevice-lab@ondevice-lab`.

## Set up the ML environment

The plugin runs torch and coremltools in a Python environment that you control, so it starts fast and you choose the versions. These commands create one in `~/ondevice-lab-env` with the versions the plugin was tested with. They download about 1 GB of packages once.

```bash
uv venv --python 3.12 ~/ondevice-lab-env
uv pip install --python ~/ondevice-lab-env/bin/python torch==2.7.0 coremltools==9.0 numpy scikit-learn
```

When you enable the plugin, Claude Code asks for the `ml_python` setting. Give it the full path of that Python, for example `/Users/you/ondevice-lab-env/bin/python`. Then run `/ondevice-lab:check-env`: it should report that the environment is ready. The [guide](docs/ondevice-lab.md#set-up) shows how to change the setting later.

## Usage

Write a Python file with a `build_model()` function that returns your `torch.nn.Module` with the same weights every time (see [how to describe a model](docs/ondevice-lab.md#describing-your-model)). Then run:

```
/ondevice-lab:ship-model path/to/model.py
```

The skill converts the model to float32 and float16, builds int8 and palettized variants, checks each one against PyTorch, measures latency on every compute unit, recommends one variant and writes the Swift wrapper. A variant that fails the numeric check is never recommended. Claude Code asks you to approve each tool the first time.

## Example result

The report for MobileNetV3-Small from the [examples](examples/ondevice-lab/README.md), with random weights fixed by a seed, measured on an Apple silicon Mac:

```text
Core ML report for MobileNetV3-Small (minimum iOS 16)
Recommendation: fp16 (median 0.27 ms on all, 5.29 MB, passes the numbers check)

| Variant | Size (MB) | Size vs fp32 | Max difference | Top-1 agreement | Passes | Median ms (unit) | Fastest unit |
|---|---|---|---|---|---|---|---|
| fp32 | 10.35 | 1.00 | 3.0e-06 | 100.0 % | yes | 1.19 (cpu_and_ne) | cpu_and_ne |
| fp16 | 5.29 | 0.51 | 1.5e-02 | 100.0 % | yes | 0.27 (all) | all |
| int8 | 2.75 | 0.27 | 3.1e-02 | 100.0 % | yes | 1.17 (cpu_only) | cpu_only |
| palette6 | 2.08 | 0.20 | 1.4e-01 | 87.5 % | no | 1.20 (cpu_only) | cpu_only |
| palette4 | 1.44 | 0.14 | 6.3e-01 | 68.8 % | no | 1.20 (cpu_and_ne) | cpu_and_ne |
```

## Tools

| Tool | What it does | Changes files |
|---|---|---|
| `check_environment` | Reports the macOS, Xcode and Swift versions and the package versions in your Python environment, with a fix for each problem. | No |
| `inspect_model` | Reads a `.mlpackage` and reports inputs, outputs, shapes, data types, size and minimum iOS version. | No |
| `convert_coreml` | Converts a PyTorch model to a Core ML ML Program with a minimum iOS version from 15 to 26 and float32 or float16 weights. | Creates a new `.mlpackage` |
| `compress_model` | Creates int8 and palettized (8, 6 or 4 bits) variants of a float32 package and reports each size against the source. | Creates new `.mlpackage` folders |
| `verify_numerics` | Executes your model file, runs PyTorch and each variant on the same random inputs and reports the differences and the top-1 agreement against a threshold (99 % by default). | No |
| `benchmark_model` | Measures load time, first prediction, median, 90th percentile, minimum, mean and standard deviation on CPU, GPU, Neural Engine and all units of this Mac. | No |
| `generate_swift_wrapper` | Writes a Swift 6 file with a protocol, an actor, Sendable input and output types and an error enum. | Creates a new `.swift` file |

Files are created in a folder named `ondevice-lab-output` inside your current project, or in the folder you name. The plugin never overwrites a file: if `model.mlpackage` exists, it writes `model-2.mlpackage`.

## What it runs

- A local server over standard input and output, written in Python. It writes no files by itself, except its own working environment inside the plugin data folder that Claude Code provides.
- The first time it starts, the Python tool manager downloads the server's dependencies (the official `mcp` package and what it needs) from the Python package index, pinned by a lock file. After that the server makes no network requests.
- `check_environment` runs the Python program you chose with a short fixed script that imports torch, coremltools, numpy and scikit-learn and prints their versions. It also asks Xcode and Swift for their versions.
- The other tools run a worker script with that same Python program. `convert_coreml` and `verify_numerics` execute your `build_model()` file there, so only use files you trust. None of the tools starts a shell or accepts commands.
- It never adds packages, never downloads models and never overwrites files.

## Limits

- The numeric check uses random inputs. It does not measure accuracy on your own data, so test a compressed variant on real samples before you ship it.
- Latencies are times on your Mac, not on an iPhone or iPad. Use them to compare variants with each other in one session.
- Models must take one fixed-shape Float32 tensor and return one tensor. Flexible shapes and image inputs are not supported yet.
- Tested with coremltools 9.0 on macOS 27 with torch 2.7.0 and 2.16.0. coremltools itself documents testing only up to torch 2.7.0.

## Repository layout

- `plugins/ondevice-lab/`: the plugin. This is what gets installed.
- `docs/`: the full guide.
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

## Changelog

See [CHANGELOG.md](plugins/ondevice-lab/CHANGELOG.md).

## Privacy

The plugin collects and sends no data of its own. See [PRIVACY.md](PRIVACY.md).

## License

MIT. See [LICENSE](LICENSE).
