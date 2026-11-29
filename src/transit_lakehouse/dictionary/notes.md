## Encodings that trip readers up

These are the rules a query writer most often gets wrong. Each one cites the decision that made it.

### Times, dates and the service day

- **Every stored instant is UTC** (`timestamptz`), and every partition is a UTC date (D-006). Local time appears only in columns named `*_local` or `local_hour`.
- **`obs_date` is the UTC date of the poll.** It is a storage partition, not a service day: a Sydney morning falls on the previous UTC date.
- **`service_date` is the GTFS service day in Sydney.** GTFS times count seconds from the service-day origin (noon minus 12 hours, local midnight except on daylight-saving change days), and they pass 24:00 for trips after midnight. `arrival_s`, `departure_s` and `first_departure_s` are in that clock.
- **`start_date` is text, `YYYYMMDD`.** It is the calendar day TfNSW says the trip runs on, so a trip timetabled after 24:00 of service day D arrives dated D + 1. Gold moves it back to D (`stg_rt_trip_state`).
- **The TfNSW quota resets at midnight AEST** (fixed UTC+10), not Sydney civil time. This is the one exception to the UTC rule.

### Change-only silver

Each realtime poll repeats most of the one before, so silver stores only changes (D-027). A row holds until the next row with the same key. To read the state at an instant `t`, take each key's latest row with `fetched_at <= t`.

| Table | Key | A new row when |
|---|---|---|
| `trip_status` | mode, trip_id, start_date | the trip appears, or its status, route, vehicle, start time, stop count or delay changes |
| `stop_prediction` | mode, trip_id, start_date, stop_sequence, stop_id | the stop appears, or its implied scheduled time, relative delay or status changes |
| `vehicle_position` | mode, vehicle_id | the vehicle's own timestamp changes |
| `alert` | alert_id | the alert appears, changes or is removed |

Every row is a function of two adjacent raw files, never of state built up over a run, so a replay rebuilds the same rows.

### Stop predictions are stored against the trip delay (D-028)

When a bus runs late, TfNSW moves every remaining stop by the same delay. Storing each stop again was most of the bus volume. So a stop's row is written only when its prediction changes **relative to the trip's current delay**, and `trip_status.current_delay_s` records each trip-delay change. To rebuild the prediction at a later moment:

```sql
-- p: the stop's latest stop_prediction row at or before t
-- d: the trip's current_delay_s at t (latest trip_status row at or before t)
p.arrival_time + to_seconds(d.current_delay_s - p.trip_delay_s)
```

When either delay is null, the row's own time stands. `fct_stop_arrival` and `fct_trip_outcome` both apply this shift. Reading `arrival_time` without it makes a late trip's stops look passed early.

### Trips leaving the feed: `REMOVED` rows (D-036, D-049)

When a trip in one trip-update snapshot is missing from the next, the worker writes a `trip_status` row with `trip_status = 'REMOVED'`, `stop_count = 0`, and the trip's last route, vehicle and delay. `REMOVED` is not a GTFS-realtime status. Filter it out when you want the trip's reported states.

A snapshot that failed to decode writes no `REMOVED` rows, so one bad file never ends every trip. A file that failed as a whole (`decode_error` starts with `read_error` or `decode_error`) writes only its `bronze.snapshot` row, and the snapshot before it stays the baseline.

### Service alerts are a type-2 history

`silver.alert.event` is `new`, `changed` or `removed`. `content_hash` is the version: the first 16 hex characters of the sha256 of the alert's serialised content. A `removed` row has only its id, event and times. `alert_scope` rows belong to one version, so join them on `alert_id` and `content_hash`. `mode` is `all`, because the alerts feed is statewide.

### Timetable versions and patterns (D-029)

Each landed static GTFS zip is a version named `<fetched_at>_<sha12>`. Agencies, routes, stops, calendars and trips are stored per version. Stop times are stored once per distinct **pattern** (a trip's ordered stops and times): `timetable_trip.pattern_id` points each trip at its pattern, and `timetable_pattern_stop` holds the pattern's rows, partitioned by the version that first used it. Filter every `timetable_*` table except the pattern tables on `version`. Gold picks the version for each service day in `stg_service_day` (D-047) and records it as `timetable_version`.

### TfNSW quirks

- **`TripDescriptor` field 7.** Some entities carry a string in field 7, which the official bindings define as a message, so a whole-message parse fails. The worker parses entity by entity and retries a failing one without field 7 (`bronze.snapshot.entities_repaired`, D-020).
- **Sydney Trains sends no `start_date`**, and one train trip id runs on several service days. Silver keeps it null. Gold splits each trip id's rows into runs and dates each from the timetable (`stg_rt_run`, D-059).
- **Sydney Trains stops carry only a stop id.** `stop_prediction.stop_sequence` is null for trains, and gold fills it from the trip's timetable pattern (D-059).
- **Sydney Trains never reports a train early.** A zero delay means on time or early by an unknown amount (`early_hidden`), and a train's origin arrival is a stale departure estimate. Neither has a real arrival time (`time_known` false, D-059).
- **Sydney Trains unplanned runs** are marked SCHEDULED on route ids starting `RTTA`, and no timetable lists them (`dq_trip_match.unplanned_trips`).
- **The Sydney Trains feed empties for about 90 seconds at 1 am Sydney** most nights. The trips it ends then are counted apart (`dq_trip_left.empty_endings`).
- **Feeds differ in how they list stops.** Bus feeds drop each stop once passed, so `stop_count` shrinks. The metro, light rail and ferry feeds keep passed stops listed to the end (D-047).
- **Realtime route ids can differ from the timetable's.** Gold takes the route from the timetable trip.
- **A mode's feed does not carry every operator.** The light rail feed is the Inner West line only, the ferry feed is Sydney Ferries only, and some bus operators publish no realtime. A trip can be `never_seen` only when its operator appeared that day (`operator_covered`, D-038).
- **The bus feed is statewide.** It includes regional operators, so the Sydney products filter on `region`.

### `never_seen` is not "did not run"

A vehicle's tracker can fail. `fct_trip_outcome.outcome = 'never_seen'` means no trip update and no vehicle position mentioned the trip while capture covered it. Public wording is "timetable honesty", and `confidence` says how strong the evidence is.
