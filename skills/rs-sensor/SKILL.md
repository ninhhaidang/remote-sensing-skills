---
name: rs-sensor
description: Sensor knowledge packs for remote sensing data — SAR, multispectral, hyperspectral, thermal, LiDAR, UAV, DEM, passive microwave, altimetry, atmosphere — each giving products and levels, the preprocessing chain, pitfalls, quality flags and typical metrics. Use when choosing, downloading, preprocessing or interpreting data of one of these types, loading only the packs named in sensors in .rs/config.yaml.
user-invocable: false
metadata:
  version: "1.1"
  last-reviewed: "2026-11-12"
---

# rs-sensor: knowledge by data type

One file per pack in `references/`, all with the same sections. Read only the packs listed in
`sensors` in `.rs/config.yaml` (before a project exists: the ones the idea involves).

| `sensors` value | Pack |
|---|---|
| `sar` | [references/sar.md](references/sar.md) — intensity and polarimetry (interferometry: rs-method `insar`) |
| `multispectral` | [references/multispectral.md](references/multispectral.md) |
| `hyperspectral` | [references/hyperspectral.md](references/hyperspectral.md) |
| `thermal` | [references/thermal.md](references/thermal.md) |
| `lidar` | [references/lidar.md](references/lidar.md) |
| `uav` | [references/uav.md](references/uav.md) — UAV and aerial imagery |
| `dem` | [references/dem.md](references/dem.md) — elevation models and terrain |
| `passive-microwave` | [references/passive-microwave.md](references/passive-microwave.md) |
| `altimetry` | [references/altimetry.md](references/altimetry.md) |
| `atmosphere` | [references/atmosphere.md](references/atmosphere.md) — trace gases and aerosols |

## How to use a pack

- **Products and levels**: pick the level the task needs; write product, level and version in
  `data/manifest.json` and the data card.
- **Preprocessing chain**: follow the order given; each step is a script with parameters in
  `configs/data/` (rs-data).
- **Pitfalls**: read before preprocessing, and again when a result is surprising (rs-diag check 6).
- **Quality flags**: apply them before any statistics, compositing or resampling (rs-stack).
- **Typical metrics**: what the community reports for this data type; the protocol's primary
  metric is still chosen in `/rs-plan` with rs-valid.

## Limits of the packs

Each pack ends with **Provider documentation** (official links) and **Review status**: the date
of the last review, and which statements were confirmed against a provider page. Everything not
listed there is general knowledge. Scale factors, flag values, band definitions and processing
versions change: confirm them in the linked documentation before relying on them, and record what
you confirmed in the data card. The references were checked to exist (CrossRef), not re-read;
cite one only after opening it (rs-research).

## A sensor without a pack

A name in `sensors` with no pack produces a warning in `rs_check.py setup`. Work from the
provider's documentation and tell the user there is no pack. To add one: copy
[references/_template.md](references/_template.md) to `references/<name>.md`, fill every section,
add the name to `KNOWN_SENSORS` in `rs-setup/scripts/rslib.py` and to
`rs-setup/references/profile.md`, and add a row to the table above.
