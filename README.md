<p align="center">
  <img src="https://raw.githubusercontent.com/Zara-Toorox/Solar-Forecast-ML/main/pictures/readme_header_hubble.png" alt="Solar Forecast ML powered by Hubble local AI" width="100%">
</p>

<h1 align="center">Toorox ForeSight HA — Phoenix V4</h1>

<p align="center">
  <strong>A transformer that learns your roof —<br>the attention model for Solar Forecast ML, running on your own hardware</strong>
</p>

<p align="center">
  <em>Your data. Your property.<br>
  Nothing leaves your Home Assistant. No cloud, no external AI, no internet connection needed.</em>
</p>

<p align="center">
  <a href="https://github.com/Zara-Toorox/TFS-HA-SFML-Transformer-AI"><img src="https://img.shields.io/badge/version-60.0.2-blue.svg" alt="Version"></a>
  <a href="https://github.com/Zara-Toorox/TFS-HA-SFML-Transformer-AI"><img src="https://img.shields.io/badge/codename-Phoenix%20V4-purple.svg" alt="Codename"></a>
  <a href="https://www.home-assistant.io/addons/"><img src="https://img.shields.io/badge/HA%20Add--on-Repository-41BDF5.svg" alt="HA Add-on"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Proprietary%20Non--Commercial-green.svg" alt="License"></a>
  <img src="https://img.shields.io/badge/platform-x86__64-lightgrey.svg" alt="Platform">
</p>

<p align="center">
  <strong>Fuel my late-night ideas with a coffee? I'd really appreciate it — it keeps this project running.</strong>
</p>

<p align="center">
  <a href="https://ko-fi.com/Q5Q41NMZZY" target="_blank"><img height="36" style="border:0px;height:36px;" src="https://ko-fi.com/img/githubbutton_sm.svg" border="0" alt="Buy Me a Coffee"></a>
</p>

---

## A second opinion that knows your roof

SFML already forecasts your solar production. ForeSight looks at the same day from a different angle: an attention model sees all your panel groups and all hours of the day at once — and learns how *your* plant really behaves.

The result goes straight into SFML: an hourly forecast for today, tomorrow and the day after, per panel group, with P10 / P50 / P90. No setup, no sensors to map — ForeSight takes everything from SFML.

- **Learns your plant.** It starts from your SFML history and keeps learning every night.
- **Learns only from clean hours.** Export limits, battery-full curtailment, MPPT throttling and clipping are left out. Snow and frost are learned.
- **Knows its own uncertainty.** The P10–P90 band is calibrated from its own past errors.
- **Small and quick.** The base model weighs less than 300 KB. On my test system (Intel i7-6500U) the first learning took three and a half minutes.

---

## Is it right for you?

**Required:** Solar Forecast ML, running with at least 5 days of history, and Home Assistant on x86-64.

**Not supported:** ARM devices — Raspberry Pi, Home Assistant Green and Yellow.

**Resources:** about 300 MB RAM at rest, up to about 650 MB while learning. Learning uses two CPU cores — once for a few minutes on first start, then a short run each night.

---

## Installation

1. **Settings → Add-ons → Add-on Store → ⋮ → Repositories**
2. Add `https://github.com/Zara-Toorox/TFS-HA-SFML-Transformer-AI`
3. Install **Toorox ForeSight HA** and start it

On first start ForeSight learns from your SFML history. Until it has finished, SFML simply uses its own forecast. After that SFML picks up ForeSight automatically.

---

## Your data stays yours

**Local AI only.** Learning and forecasting run inside your own Home Assistant. No cloud language models, no external AI services.

**No telemetry, no analytics, no tracking.** I cannot see whether you installed it, how you use it or what your system produces.

**No internet needed.** ForeSight reads weather and production from SFML. It makes no external requests of its own.

---

## Protected code

The core of ForeSight is protected with PyArmor, the base model is AES-256 encrypted. The reasons: preventing the source from being used for AI training without permission, protecting work that took considerable effort, and responding to code having been copied into commercial products in the past.

ForeSight is free for personal use and the source is available to read. Developers with a serious interest can get the complete code on request. Protection does not change behaviour — the add-on works exactly like an unprotected build.

---

## Licence and credits

Proprietary Non-Commercial — free for personal and educational use. See [LICENSE](LICENSE).

**Developer:** [Zara-Toorox](https://github.com/Zara-Toorox)

Thanks to the simon42 community for testing, feedback and discussion.

[Website](https://solarforecastml.com/en/) · [simon42 Community](https://community.simon42.com/t/ueber-die-kategorie-einrichtung-hilfe/79817) · [Issues](https://github.com/Zara-Toorox/TFS-HA-SFML-Transformer-AI/issues)
