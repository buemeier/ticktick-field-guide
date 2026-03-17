<!-- filename_hint: README.md -->

# 🧭 TickTick Field Guide

Public proof-of-concept for understanding TickTick create fields through real live tests.

Disclaimer:
- This project is not affiliated with TickTick.
- It is a research and documentation repo, not legal advice or an official API specification.

Language note:
- English is the primary public language in this repo.
- The Danish counterpart is [README.da.md](README.da.md).
- The Danish and English docs are intended to contain the same meaning.

## What this repo does

- 🛰️ reads your TickTick projects and lists through the Open API
- 🧪 creates clearly labeled test tasks in a dedicated test list
- 🔬 tests unclear fields such as `parentId`, `items`, `tags`, `status`, and `createdTime`
- 📝 writes readable Markdown reports so the results can be shared

## What this repo is not trying to be

- not a full TickTick SDK
- not a complete backup importer
- not a hidden writer to arbitrary lists

## Requirements

- Python 3.12
- a TickTick API token in `.env`
- a dedicated test list in TickTick

## Setup

1. Create a virtual environment.
2. Install the repo locally with `pip install -e .`.
3. Fill out `.env` from `.env.example`.
4. Copy `config/ticktick.example.yaml` to `config/ticktick.yaml`.
5. Set `live_test_project_name` and `live_create_allowed_project_names` to your test list.

## Commands

- `python -m ticktick_field_guide.cli live-probe`
- `python -m ticktick_field_guide.cli live-create-experiment`
- `python -m ticktick_field_guide.cli live-field-scan`

## Safety

- write access should only target a dedicated test list
- `config/ticktick.yaml` restricts which lists are allowed for create tests
- reports are written to `output/`

## Guides

- 🧭 [Field Guide](docs/TICKTICK_FIELD_GUIDE.md)
- 🇩🇰 [Field Guide in Danish](docs/TICKTICK_FIELD_GUIDE.da.md)
- 📚 [Example: live create](docs/examples/LIVE_CREATE_EXPERIMENT.md)
- 📚 [Example: live field scan](docs/examples/LIVE_FIELD_SCAN.md)
- 🌱 [Repo scope](docs/REPO_SCOPE.md)

## Community health

- ⚖️ [License](LICENSE)
- 🤝 [Contributing](CONTRIBUTING.md)
- 🛡️ [Security policy](SECURITY.md)
