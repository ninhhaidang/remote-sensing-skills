---
name: rs-sensor
description: PLANNED (not implemented yet). Sensor knowledge packs (SAR, multispectral, hyperspectral, thermal, LiDAR, UAV, DEM, passive microwave/altimetry/atmosphere) loaded according to sensors in .rs/config.yaml.
user-invocable: false
---

# rs-sensor

**Status: planned — not written yet (v0.1.0).** This file fixes the skill's scope and the contracts the core skills already rely on. Until it is written, do the work with the user directly, produce the files listed under *Contract*, and say that this skill is not implemented yet.

## Scope

- One file per pack in `references/<pack>.md` with the same sections: data products and levels, preprocessing chain, common pitfalls, quality flags, typical metrics, key references.
- Only packs named in `sensors` are loaded.
- A template for adding a new sensor.

## Contract

- Pack names must match `KNOWN_SENSORS` in `rs-setup/scripts/rslib.py`: sar, multispectral, hyperspectral, thermal, lidar, uav, dem, passive-microwave, altimetry, atmosphere.
