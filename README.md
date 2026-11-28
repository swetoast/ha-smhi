# SMHI Weather for Home Assistant

Bring SMHI's `snow1g` point forecast into Home Assistant. Use the weather entity for a dashboard forecast, or add sensors for precipitation, clouds, thunderstorm probability and everyday questions such as how warm to dress or whether frost is likely.

The weather entity's **current conditions come from the forecast**, not a live weather station. Comfort, clothing and risk indicators are calculated by the integration; they are not official SMHI warnings or observed conditions.

## Requirements

- A Home Assistant installation that supports the integration. The repository's `hacs.json` declares **2024.11.0** as the minimum; this is a HACS metadata value, not a claim that this release has been tested on that version.
- Internet access to SMHI Open Data and a location within the SMHI forecast grid. No API key is required.

## Installation

### HACS

1. In HACS, open **Custom repositories** from the menu.
2. Add [swetoast/ha-smhi](https://github.com/swetoast/ha-smhi) as an **Integration**.
3. Download **SMHI Weather** and restart Home Assistant.
4. Go to **Settings > Devices & services > Add integration**, then select **SMHI**.

### Manual

Copy `custom_components/smhi` from the repository into your Home Assistant configuration directory so the final path is `config/custom_components/smhi/`. Restart Home Assistant, then add **SMHI** under **Settings > Devices & services**.

## Set up a location

1. Enter a name, or keep the default `SMHI`.
2. Use the Home Assistant Home coordinates or turn that option off and enter a custom latitude and longitude.
3. Confirm the forecast grid point and timestamps returned by SMHI.
4. Choose which optional sensor groups to create. All six are enabled by default.

You can add entries for different coordinates. To rename or move an existing entry, use **Reconfigure** from its menu. The Home location option copies your Home Assistant coordinates at setup or reconfiguration; if you move your Home location later, reconfigure the entry to pick up the change.

### Options

Open **Configure** on the entry. Saving the options reloads the integration automatically.

| Section | Setting | Default | What it does |
|---|---|---|---|
| Updates and data | Forecast steps to keep | 70 | Limits how many forecast steps are kept from SMHI's response. A step is not necessarily one hour. |
| Updates and data | Update interval | 30 minutes | Sets how often Home Assistant requests a fresh point forecast. |
| Sensor groups | Comfort, Frost, Slippery, Weather impact, Practical, Thermal comfort | All on | Controls which optional entities are created. |

Turning a group off removes its entities from the entity registry. Check dashboard cards and automations that use them before disabling a group.

## Weather and forecasts

The weather entity is typically `weather.smhi` for an entry named `SMHI`. Use the entity ID shown in your instance if you gave the entry a different name or already have an entity with that ID.

- **Current conditions:** Uses the first valid forecast timestamp at or after now, or the last timestamp if all retained steps are in the past. The entity exposes temperature, pressure, humidity, wind and gusts, cloud cover and visibility when SMHI supplies them.
- **Hourly:** Preserves the timestamps SMHI provides. Steps are usually hourly early in the forecast, then farther apart. The integration does not fill those later gaps with synthetic hourly values.
- **Twice daily:** Groups steps into day (06:00 to 18:00) and night (18:00 to 06:00) in Home Assistant's time zone. The early morning belongs to the previous evening's night period.
- **Daily:** Groups steps by local calendar date. Daily and twice-daily summaries use the lowest and highest retained temperatures, peak wind and gusts, summed precipitation amounts, and the highest step precipitation probability. That peak is not a calculated probability for the whole period.

The weather forecasts prefer SMHI's deterministic precipitation amount and fall back to the ensemble mean when it is missing. A clear sky maps to `clear-night` after sunset for current conditions and hourly forecasts, using the configured location. Twice-daily forecasts use their day/night periods instead.

### Use a forecast in an automation

```yaml
- action: weather.get_forecasts
  target:
    entity_id: weather.smhi
  data:
    type: daily
  response_variable: smhi_forecast
```

Use `hourly`, `twice_daily` or `daily` for `type`. The response is keyed by the weather entity ID.

## Entities

Find the entities under the configured SMHI device. Home Assistant generates their IDs; use the IDs shown in your instance when building automations.

### Core entities

| Entity | Type | What it shows |
|---|---|---|
| SMHI (or your entry name) | Weather | Forecast-derived current conditions and three forecast views. |
| Precipitation | Sensor | Forecast precipitation amount in mm, with ensemble statistics when available. |
| Clouds | Sensor | Total cloud cover in octas (0 to 8), with low, medium and high cloud information. The weather entity reports total cover as a percentage. |
| Thunderstorm Probability | Sensor | SMHI's forecast probability in percent. It does not detect lightning. |
| Symbol Code | Diagnostic sensor | SMHI weather symbol code (1 to 27). |
| Metadata | Diagnostic sensor | Forecast timestamps and grid-point information. |
| Safety: Fog Probability | Sensor | An estimate based on forecast visibility and humidity. |
| Safety: Black Ice Risk | Sensor | A calculated category: `none`, `low`, `moderate`, `high` or `very_high`. |
| Safety: Weather Change Alert | Sensor | A calculated category: `stable`, `minor`, `moderate`, `significant` or `severe`. |
| API problem | Diagnostic binary sensor | On when the latest update fails. Includes `last_success` and `last_error`. |

The three Safety sensors above are created independently of the optional groups. They are estimates, not real-time hazard detections.

### Optional groups

| Group | Entities | What it shows |
|---|---|---|
| Comfort | Comfort: Feels Like | Apparent temperature using wind chill or heat index when applicable. |
| Frost | Frost: Risk; Frost: Possible (binary) | Frost score from temperature, humidity and dew point. The binary sensor uses a score above 60. |
| Slippery | Slippery: Risk; Slippery: Conditions (binary) | Score based on temperature near freezing, frozen precipitation share and precipitation amount. The binary sensor uses a score above 50. |
| Weather impact | Impact: Severity | A combined weather severity score, not an official warning level. |
| Practical | Practical: Clothing; Practical: Sleep; Practical: Exercise; Practical: Exercise Perception | Clothing insulation in CLO, a sleep comfort score, and an outdoor exercise score and category. |
| Thermal comfort | Thermal: Comfort; Thermal: Humidity; Thermal: Heat Stress; Thermal: Heat Stress Perception; Thermal: Humidity Perception | Thermal comfort index, dew point and humidity metrics, and heat stress and humidity comfort categories. |

### Clothing and thermal comfort

- **Clothing:** `forecast_hourly` and `forecast_daily` contain clothing estimates derived from the weather forecast. They follow the retained forecast data, so the per-step estimates need not be exactly one hour apart. The sleep score uses outdoor forecast inputs; it does not measure your bedroom.
- **Thermal comfort:** Depending on conditions, the sensor can report a heat index, summer comfort index, Thom's discomfort index, or actual temperature. The `scharlau_index`, `scharlau_perception` and `scharlau_type` attributes show the seasonal Scharlau calculation when applicable. Summer and winter use the Scharlau formulas also used by [thermal_comfort](https://github.com/dolezsa/thermal_comfort); spring and autumn use this integration's own transition indices. If the preferred season's index does not apply, another valid seasonal index can be used.

Risk and comfort scores are rules of thumb, not calibrated probabilities or guarantees of safe conditions. Do not use them as a substitute for official weather warnings.

## Data and language

- **Missing values:** SMHI's missing-value marker is not shown as a reading. Forecast rows omit fields that are not available. A missing frozen share is different from a forecast share of zero.
- **Frozen precipitation:** The chance of frozen precipitation and the frozen share of the precipitation are different measures. The integration converts the chance from a fraction to a percentage where exposed; the frozen share is already reported as a percentage by SMHI.
- **Recorder:** `raw_current` and `raw_forecast` on the weather entity and `forecast_hourly` and `forecast_daily` on the Clothing sensor are available to dashboards and templates but are excluded from recorded state attributes. No recorder configuration is needed for these exclusions.
- **Language:** Setup and options have English and Swedish translations. Selected labels and attributes are translated; not every descriptive attribute is localised. Use an enum sensor's state key, not its translated label, in automation conditions.

## Troubleshooting

- **Setup says the location is out of bounds:** Check the latitude and longitude and confirm the point is within the SMHI forecast grid. The setup confirmation shows which grid point SMHI returned.
- **The forecast stops changing:** Check **API problem** and its `last_success` and `last_error` attributes. After a successful load, a failed update leaves the last good forecast in use. Visible values are not proof that the latest update succeeded.
- **There are fewer forecast rows than expected:** The step setting is a cap, not a guarantee. SMHI may return fewer steps, invalid rows can be skipped, and the daily and twice-daily views group the retained steps.
- **An optional sensor is missing:** Open **Configure > Sensor groups** and enable its group.
- **The forecast is for the wrong location:** Use **Reconfigure** and confirm the coordinates. An entry cannot be moved to coordinates that already have another SMHI entry.
- **Reporting an issue:** Download diagnostics for the integration and review the file before sharing it. Coordinate fields are redacted from structured data, but error details can still contain request information. Report issues in the [issue tracker](https://github.com/swetoast/ha-smhi/issues).

## Data source and license

Forecasts come from the [SMHI Open Data snow1g point forecast](https://opendata.smhi.se/metfcst/snow1gv1/). This custom integration is not affiliated with SMHI. The integration code is distributed under the [MIT License](LICENSE).
