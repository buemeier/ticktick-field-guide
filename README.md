<!-- filename_hint: README.md -->

# 🧭 TickTick Field Guide

Public proof-of-concept for understanding TickTick create fields through real live tests.

## ✨ TL;DR

🧪 This repo helps you safely test and document how TickTick Open API create fields actually behave, using small reproducible experiments in a dedicated test list.

## ⚠️ Disclaimer

- 🏷️ This project is not affiliated with TickTick.
- 📚 It is a research and documentation repo, not legal advice or an official API specification.

## 🧭 Scope, Up Front

- 🧪 This repo is for **proof-of-concept testing in dedicated test lists**.
- 🚫 It is **not** a general importer, a production integration, or a support service.
- 🔍 If you use it, assume you are experimenting and verifying, not relying on an official spec.

## 🌍 Language Note

- 🇬🇧 English is the primary public language in this repo.
- 🇩🇰 The Danish counterpart is [README.da.md](README.da.md).
- 🔁 The Danish and English docs are intended to contain the same meaning.

## 💛 Why This Exists

💛 This repo exists because figuring out how TickTick works, or how TickTick can be used, has been unexpectedly difficult and more frustrating than expected.

🎉 It has been a real pleasure when it started to work, because TickTick is something I genuinely use in my daily life.

🌱 I am also genuinely excited about cracking it and finding a way to make it work.

🔦 The goal is to make that path clearer, safer, and easier for the next person.

## 🧰 What This Repo Does

- 🛰️ reads your TickTick projects and lists through the Open API
- 🧪 creates clearly labeled test tasks in a dedicated test list
- 🔬 tests unclear fields such as `parentId`, `items`, `tags`, `status`, and `createdTime`
- 📝 writes readable Markdown reports so the results can be shared

## 🚫 What This Repo Is Not Trying To Be

- 🧱 not a full TickTick SDK
- 📦 not a complete backup importer
- 🚪 not a hidden writer to arbitrary lists

## 🧩 Requirements

- 🐍 Python 3.12
- 🔑 a TickTick API token in `.env`
- 📋 a dedicated test list in TickTick

## ⚙️ Setup

1. 🧪 Create a virtual environment.
2. 📦 Install the repo locally with `pip install -e .`.
3. 🔑 Fill out `.env` from `.env.example`.
4. 📄 Copy `config/ticktick.example.yaml` to `config/ticktick.yaml`.
5. 🎯 Set `live_test_project_name` and `live_create_allowed_project_names` to your test list.

## ⌨️ Commands

- 🛰️ `python -m ticktick_field_guide.cli live-probe`
- 🧪 `python -m ticktick_field_guide.cli live-create-experiment`
- 🔬 `python -m ticktick_field_guide.cli live-field-scan`

## 🛡️ Safety

- 🎯 write access should only target a dedicated test list
- 🔒 `config/ticktick.yaml` restricts which lists are allowed for create tests
- 📝 reports are written to `output/`

## 🤝 Feedback

- 🤝 Preferred channel: GitHub issues
- 🔬 Best fit: reproducible field findings, small documentation fixes, and small usability or safety improvements
- 🚫 Not offered here: personal support, account troubleshooting, or review of private exports
- ✨ If you open an issue, keep it small, specific, and free of secrets or personal data

## 📚 Guides

- 🧭 [Field Guide](docs/TICKTICK_FIELD_GUIDE.md)
- 🇩🇰 [Field Guide in Danish](docs/TICKTICK_FIELD_GUIDE.da.md)
- 📚 [Example: live create](docs/examples/LIVE_CREATE_EXPERIMENT.md)
- 📚 [Example: live field scan](docs/examples/LIVE_FIELD_SCAN.md)
- 🌱 [Repo scope](docs/REPO_SCOPE.md)

## 🌱 Community Health

- ⚖️ [License](LICENSE)
- 🤝 [Contributing](CONTRIBUTING.md)
- 🛡️ [Security policy](SECURITY.md)
