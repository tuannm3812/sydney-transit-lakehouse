---
title: Did the bus turn up?
hide_title: true
sidebar_position: 1
---

<script>
  // Hours as the page's text writes them: midnight, 3 am, noon, 3 pm.
  const hourLabel = (h) => (h < 0 || h > 23 ? ''
    : h === 0 ? 'midnight' : h === 12 ? 'noon'
    : h < 12 ? `${h} am` : `${h - 12} pm`);
  // Home page as Mike's chosen Sample D (11 Dec 2026): the ghost leads,
  // one finding per tile, tiles sized by importance (dashboard/DESIGN.md).
  // Official TfNSW mode symbols (static/modes/, as in the decks).
  const modeIcons = {
    'Bus': 'bus', 'Trains': 'train', 'Metro': 'metro',
    'Light rail': 'lightrail', 'Ferries': 'ferry'
  };
  const icon = (m) => modeIcons[m] ? `/modes/${modeIcons[m]}.png` : null;
  const num = (n) => Number(n ?? 0).toLocaleString('en-AU');

  // The 1,000-dot picture: 50 columns by 20 rows. Dots that did not run
  // are spread through the grid by a fixed stride, so the picture is the
  // same on every load.
  function dots(cancelled, ghost) {
    const kind = new Array(1000).fill('ran');
    // ghosts in the middle rows, spaced apart; the dots under each one
    // (a 3 by 3 block) are left out so the ghost reads clearly
    const ghostAt = new Array(ghost).fill(0).map((_, i) => 474 + 6 * i - 3 * (ghost - 1));
    const hidden = new Set();
    ghostAt.forEach((g) => {
      for (const dr of [-1, 0, 1]) for (const dc of [-1, 0, 1]) hidden.add(g + dr * 50 + dc);
    });
    let placed = 0;
    for (let i = 0; placed < cancelled && i < 4000; i++) {
      const j = (97 + i * 389) % 1000;
      if (!hidden.has(j) && kind[j] === 'ran') { kind[j] = 'cancelled'; placed++; }
    }
    const out = [];
    kind.forEach((k, i) => {
      if (!hidden.has(i)) out.push({ k, x: 6 + (i % 50) * 13, y: 6 + Math.floor(i / 50) * 13 });
    });
    ghostAt.forEach((g) => out.push({ k: 'ghost', x: 6 + (g % 50) * 13, y: 6 + Math.floor(g / 50) * 13 }));
    return out;
  }
  const ghostPath = 'M1 23V11a10 10 0 0 1 20 0v12l-3.4-3-3.3 3-3.3-3-3.3 3-3.3-3z';
</script>

```sql totals
select
    count(*) as service_days,
    sum(trips_judged) as trips_judged,
    format('{:.1f}%', 100 * sum(trips_ran) / nullif(sum(trips_judged), 0))
        as ran_label,
    sum(trips_missing) as trips_missing,
    sum(trips_vanished) as trips_vanished,
    sum(trips_missing + trips_vanished) as ghosts,
    format('{:,}', sum(trips_judged)::bigint) as judged_label,
    format('{:,}', (sum(trips_scheduled) - sum(trips_judged))::bigint)
        as unjudged_label,
    strftime(min(service_date), '%-d %B') as first_label,
    strftime(max(service_date), '%-d %B %Y') as last_label,
    -- per 1,000 checked trips, for the dot picture (at least one ghost
    -- dot when there were any ghosts)
    round(1000 * sum(trips_ran) / nullif(sum(trips_judged), 0))::int
        as per_k_ran,
    greatest(
        round(1000 * sum(trips_missing + trips_vanished)
            / nullif(sum(trips_judged), 0)),
        case when sum(trips_missing + trips_vanished) > 0 then 1 else 0 end
    )::int as per_k_ghost
from transit.service_days
```

```sql worst_mode
-- The mode with the lowest share that ran (1,000 checked trips or more).
select
    mode_name,
    format('{:.1f}%', 100 * sum(trips_ran) / nullif(sum(trips_judged), 0))
        as ran_label,
    round(1 / nullif(1 - sum(trips_ran) / nullif(sum(trips_judged), 0), 0))::int
        as one_in,
    case
        when sum(trips_cancelled) >= 0.9 * (sum(trips_judged) - sum(trips_ran))
            then 'Nearly all the rest were cancelled.'
        when sum(trips_cancelled) > 0.5 * (sum(trips_judged) - sum(trips_ran))
            then 'Most of the rest were cancelled.'
        else 'Most of the rest were flagged as ghosts.'
    end as rest_label,
    sum(trips_ran) / nullif(sum(trips_judged), 0) < 0.97 as stands_out
from transit.route_honesty
group by all
having sum(trips_judged) >= 1000
order by sum(trips_ran) / nullif(sum(trips_judged), 0)
limit 1
```

```sql worst_mode_days
select
    strftime(service_date, '%-d') as dom,
    1 - sum(trips_ran) / nullif(sum(trips_judged), 0) as not_ran,
    format('{:.0f}%', 100 * (1 - sum(trips_ran) / nullif(sum(trips_judged), 0)))
        as not_ran_label,
    (1 - sum(trips_ran) / nullif(sum(trips_judged), 0))
        / max(1 - sum(trips_ran) / nullif(sum(trips_judged), 0)) over ()
        as scaled
from transit.route_honesty
where mode_name = (select mode_name from ${worst_mode})
group by service_date
order by service_date
```

```sql by_mode
select
    mode_name,
    sum(trips_ran) / nullif(sum(trips_judged), 0) as ran_share,
    format('{:.1f}%', 100 * sum(trips_ran) / nullif(sum(trips_judged), 0))
        as ran_label
from transit.route_honesty
group by all
having sum(trips_judged) >= 1000
order by ran_share desc
```

```sql bus_hours
-- Weekday bus gaps by hour; hours with fewer than 50 gaps draw no bar.
select
    local_hour as hour,
    case when sum(headways) >= 50
        then sum(bunched) / sum(headways) else 0 end as share
from transit.bunching_by_hour
where mode = 'bus' and day_type = 'weekday'
group by all
order by hour
```

```sql bus_peak
select
    hour,
    case
        when hour = 0 then 'midnight'
        when hour = 12 then 'noon'
        when hour < 12 then hour::int::varchar || ' am'
        else (hour - 12)::int::varchar || ' pm'
    end as hour_label,
    share,
    format('{:.1f}%', 100 * share) as share_label
from ${bus_hours}
order by share desc
limit 1
```

```sql top_routes
select
    route_short_name as route,
    count(*) as bunches
from transit.bunching_events
group by mode, region, route_id, route_short_name
order by bunches desc
limit 2
```

{#if totals.length > 0 && totals[0].service_days > 0}

<section class="hero">
  <div class="hero-text">
    <h1>Did the bus turn up?</h1>
    <p class="hero-answer">We checked {totals[0].judged_label} timetabled trips in Sydney and beyond. <b>{totals[0].ran_label} ran.</b></p>
    <p class="hero-meta">{totals[0].first_label} to {totals[0].last_label}. <a href="/about#how-a-trip-is-judged">How we check</a></p>
    <nav class="hero-actions" aria-label="Start here">
      <a class="primary" href="/ghosts">See ghost trips</a>
      <a href="/replay">Watch the replay</a>
      <a href="/results/index.html">Read the results</a>
    </nav>
  </div>
  <figure class="hero-picture">
    <figcaption>Out of every 1,000 trips</figcaption>
    <svg viewBox="0 0 650 262" role="img" aria-label="Of every 1,000 checked trips, about {totals[0].per_k_ran} ran, {1000 - totals[0].per_k_ran - totals[0].per_k_ghost} were cancelled and {totals[0].per_k_ghost} {totals[0].per_k_ghost === 1 ? 'was a ghost' : 'were ghosts'}">
      {#each dots(Math.max(0, 1000 - totals[0].per_k_ran - totals[0].per_k_ghost), totals[0].per_k_ghost) as d}
        {#if d.k === 'ghost'}
          <g class="dot-ghost" transform="translate({d.x - 14} {d.y - 15}) scale(1.27)"><path d={ghostPath} /><circle class="eye" cx="7.6" cy="10.5" r="2" /><circle class="eye" cx="14.4" cy="10.5" r="2" /></g>
        {:else}
          <circle class="dot-{d.k}" cx={d.x} cy={d.y} r="4.6" />
        {/if}
      {/each}
    </svg>
    <ul class="hero-key">
      <li><span class="key-dot ran"></span><b>{totals[0].per_k_ran}</b> ran</li>
      <li><span class="key-dot cancelled"></span><b>{1000 - totals[0].per_k_ran - totals[0].per_k_ghost}</b> cancelled</li>
      <li><svg class="ghost" viewBox="0 0 22 24" aria-hidden="true"><path d={ghostPath} /><circle class="eye" cx="7.6" cy="10.5" r="2" /><circle class="eye" cx="14.4" cy="10.5" r="2" /></svg><b>{totals[0].per_k_ghost}</b> {totals[0].per_k_ghost === 1 ? 'ghost' : 'ghosts'}</li>
    </ul>
  </figure>
</section>

<div class="bento">

  {#if worst_mode.length > 0 && worst_mode[0].stands_out}
  <section class="tile span7">
    <span class="tile-eyebrow">{#if icon(worst_mode[0].mode_name)}<img class="mode-icon" src={icon(worst_mode[0].mode_name)} alt="" />{/if}{worst_mode[0].mode_name}</span>
    <h2 class="tile-big">1 in {worst_mode[0].one_in} {worst_mode[0].mode_name.toLowerCase()} trips was cancelled or flagged as a ghost</h2>
    <p>{worst_mode[0].ran_label} ran, against {totals[0].ran_label} across all modes. {worst_mode[0].rest_label} Bars show the share cancelled or flagged each day. A ghost flag is a lead, not proof that the trip did not run.</p>
    <div class="tile-bars days">
      {#each worst_mode_days as d}
        <div class="tb" class:peak={d.scaled === 1}>
          <span class="tb-value">{d.scaled === 1 ? d.not_ran_label : ''}</span>
          <span class="tb-bar" style="height: {Math.max(2, 150 * d.scaled)}px"></span>
          <span class="tb-label">{d.dom}</span>
        </div>
      {/each}
    </div>
  </section>
  {/if}

  <section class="tile ghosts span5">
    <span class="tile-eyebrow">Ghost trips</span>
    <h2>{num(totals[0].ghosts)} trips went missing from the feed</h2>
    <div class="ghost-row" aria-hidden="true">
      {#each new Array(Math.min(60, Math.ceil(totals[0].ghosts / 25))) as _, i}
        <svg class="ghost" class:ghost-line={i >= Math.round(Math.min(60, Math.ceil(totals[0].ghosts / 25)) * totals[0].trips_vanished / Math.max(1, totals[0].ghosts))} viewBox="0 0 22 24"><path d={ghostPath} /><circle class="eye" cx="7.6" cy="10.5" r="2" /><circle class="eye" cx="14.4" cy="10.5" r="2" /></svg>
      {/each}
    </div>
    <div class="tile-foot">
      <span><svg class="ghost" viewBox="0 0 22 24" aria-hidden="true"><path d={ghostPath} /><circle class="eye" cx="7.6" cy="10.5" r="2" /><circle class="eye" cx="14.4" cy="10.5" r="2" /></svg>{num(totals[0].trips_vanished)} vanished mid-route</span>
      <span><svg class="ghost ghost-line" viewBox="0 0 22 24" aria-hidden="true"><path d={ghostPath} /><circle class="eye" cx="7.6" cy="10.5" r="2" /><circle class="eye" cx="14.4" cy="10.5" r="2" /></svg>{num(totals[0].trips_missing)} never seen</span>
      <span class="small">One ghost is about 25 trips. <a href="/ghosts">Every flagged trip</a></span>
    </div>
  </section>

  {#if by_mode.length > 0}
  <section class="tile span4">
    <span class="tile-eyebrow">By mode</span>
    <h2>{by_mode[0].mode_name} ran best</h2>
    <ol class="mode-list">
      {#each by_mode as m}
        <li class:worst={worst_mode.length > 0 && worst_mode[0].stands_out && m.mode_name === worst_mode[0].mode_name}>{#if icon(m.mode_name)}<img class="mode-icon" src={icon(m.mode_name)} alt="" />{/if}<span>{m.mode_name}</span><b>{m.ran_label}</b></li>
      {/each}
    </ol>
  </section>
  {/if}

  {#if bus_peak.length > 0}
  <section class="tile span5">
    <span class="tile-eyebrow"><img class="mode-icon" src="/modes/bus.png" alt="" />Bunching</span>
    <h2>Buses bunch most at {bus_peak[0].hour_label}</h2>
    <p>Share of weekday bus gaps that were bunched, by hour. At the peak, {bus_peak[0].share_label}.</p>
    <div class="tile-bars hours">
      {#each bus_hours as h}
        <div class="tb" class:peak={h.hour === bus_peak[0].hour}>
          <span class="tb-bar" style="height: {Math.max(2, 120 * h.share / bus_peak[0].share)}px"></span>
          <span class="tb-label">{h.hour % 6 === 0 ? hourLabel(h.hour) : ''}</span>
        </div>
      {/each}
    </div>
  </section>
  {/if}

  {#if top_routes.length > 0}
  <section class="tile route span3">
    <span class="tile-eyebrow">Most bunched route</span>
    <h2 class="route-name">{top_routes[0].route}</h2>
    <p>{num(top_routes[0].bunches)} bunches in {totals[0].service_days} days{#if top_routes.length > 1 && top_routes[0].bunches >= 2 * top_routes[1].bunches}, more than twice any other route{/if}. <a href="/bunching">Bunching radar</a></p>
  </section>
  {/if}

  <a class="tile dark span7" href="/replay">
    <span class="tile-eyebrow">Map replay</span>
    <span class="tile-big h2">Watch Sydney move</span>
    <span class="tile-text">An hour of recorded buses, trains and ferries, played back.</span>
    <span class="tile-button">Open the map</span>
  </a>

  <section class="tile span5">
    <span class="tile-eyebrow">Data quality</span>
    <h2>How sure are we?</h2>
    <p>A flag is a lead, not proof: a vehicle can run with a broken tracker. Another {totals[0].unjudged_label} timetabled trips could not be judged, because the feed was not captured for their whole run or their operator published no live data that day.</p>
    <a class="tile-pill" href="/quality">See the checks</a>
  </section>

</div>

{#if totals[0].service_days < 7}
<p class="notice"><b>Early results.</b> A few days are not a pattern, so treat route rankings as leads, not verdicts.</p>
{/if}

{:else}

<div class="lede">
  <h1 class="question">Did the bus turn up?</h1>
</div>

<p class="notice" role="status">No judged service days are published in this edition yet.</p>

{/if}
