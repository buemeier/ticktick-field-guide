<!-- filename_hint: README.da.md -->

# 🧭 TickTick Field Guide

Offentlig proof-of-concept til at forstå TickTick create-felter gennem rigtige live-tests.

## ✨ TL;DR

🧪 Dette repo hjælper dig med sikkert at teste og dokumentere, hvordan TickTick Open API create-felter faktisk opfører sig, via små reproducerbare eksperimenter i en dedikeret testliste.

## ⚠️ Note

- 🏷️ Projektet er ikke tilknyttet TickTick.
- 📚 Det er et research- og dokumentationsrepo, ikke juridisk rådgivning eller en officiel API-spec.

## 🌍 Sprog-Note

- 🇬🇧 Engelsk er det primære offentlige sprog i dette repo.
- 🇩🇰 Den engelske hovedversion er [README.md](README.md).
- 🔁 Den danske og engelske dokumentation er tænkt til at have samme betydning.

## 💛 Why This Exists

💛 Dette repo findes, fordi det har været uventet svært og mere frustrerende end forventet at finde ud af, hvordan TickTick fungerer, eller hvordan TickTick kan bruges.

🎉 Det har været en stor fornøjelse, når det begyndte at virke, fordi TickTick er noget, jeg faktisk bruger i mit daglige liv.

🌱 Jeg er også oprigtigt begejstret for at cracke det og finde en måde at få det til at virke på.

🔦 Målet er at gøre den vej tydeligere, tryggere og lettere for den næste person.

## 🧰 Hvad Repoet Gør

- 🛰️ læser dine TickTick-projekter og lister via Open API
- 🧪 opretter tydeligt mærkede testopgaver i en dedikeret testliste
- 🔬 tester uklare felter som `parentId`, `items`, `tags`, `status` og `createdTime`
- 📝 skriver læsbare Markdown-rapporter, så resultaterne kan deles

## 🚫 Hvad Repoet Ikke Prøver At Være

- 🧱 ikke en fuld TickTick-SDK
- 📦 ikke en komplet backup-importer
- 🚪 ikke skjult skrivning til vilkårlige lister

## 🧩 Krav

- 🐍 Python 3.12
- 🔑 en TickTick API-token i `.env`
- 📋 en dedikeret testliste i TickTick

## ⚙️ Opsætning

1. 🧪 Opret et virtuelt miljø.
2. 📦 Installer repoet lokalt med `pip install -e .`.
3. 🔑 Udfyld `.env` ud fra `.env.example`.
4. 📄 Kopiér `config/ticktick.example.yaml` til `config/ticktick.yaml`.
5. 🎯 Sæt `live_test_project_name` og `live_create_allowed_project_names` til din testliste.

## ⌨️ Kommandoer

- 🛰️ `python -m ticktick_field_guide.cli live-probe`
- 🧪 `python -m ticktick_field_guide.cli live-create-experiment`
- 🔬 `python -m ticktick_field_guide.cli live-field-scan`

## 🛡️ Sikkerhed

- 🎯 skriveadgang bør kun pege på en dedikeret testliste
- 🔒 `config/ticktick.yaml` begrænser hvilke lister der er tilladt til create-tests
- 📝 rapporter skrives til `output/`

## 🤝 Feedback

- 🤝 Foretrukken kanal: GitHub issues
- 🔬 Bedste fit: reproducerbare feltfund, små dokumentationsrettelser og små usability- eller safety-forbedringer
- 🚫 Ikke tilbudt her: personlig support, kontotroubleshooting eller gennemgang af private eksporter
- ✨ Hvis du åbner en issue, så hold den lille, konkret og fri for hemmeligheder eller persondata

## 📚 Guides

- 🧭 [Field Guide](docs/TICKTICK_FIELD_GUIDE.md)
- 🇩🇰 [Field Guide på dansk](docs/TICKTICK_FIELD_GUIDE.da.md)
- 📚 [Eksempel: live create](docs/examples/LIVE_CREATE_EXPERIMENT.md)
- 📚 [Eksempel: live field scan](docs/examples/LIVE_FIELD_SCAN.md)
- 🌱 [Repo scope](docs/REPO_SCOPE.md)

## 🌱 Community Health

- ⚖️ [Licens](LICENSE)
- 🤝 [Contributing](CONTRIBUTING.md)
- 🛡️ [Security policy](SECURITY.md)
