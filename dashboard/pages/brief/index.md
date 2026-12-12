---
title: Daily brief
hide_title: true
sidebar_position: 2
hide_toc: true
---

<!--
  The daily brief (D-091): the newest service day written up, then the
  archive of every day the site publishes. The text is written by
  gold/brief.py when the extract is published; dated pages are
  /brief/[day].
-->

```sql archive
select
    day,
    short_label,
    day_label,
    any_value(headline) filter (where section = 'summary') as headline,
    -- one fact that tells the days apart: the route with most ghosts
    any_value(headline) filter (
        where section = 'ghosts' and item = 1
        and headline <> 'No route stood out for ghost trips'
    ) as ghost_lead,
    count(*) filter (
        where section = 'quality' and headline <> 'No data-quality flags'
    ) as flags
from transit.briefs
group by all
order by day desc
```

```sql latest
select *
from transit.briefs
where day = (select max(day) from transit.briefs)
```

<script>
  $: days = Array.from(archive ?? []);
</script>

{#if days.length === 0}

<div class="lede">
  <span class="eyebrow">Daily brief</span>
  <h1 class="question">No brief yet.</h1>
  <p class="context">The brief is written each morning from the newest complete service day.</p>
</div>

{:else}

<BriefDay rows={Array.from(latest)} older={days[1]} />

<section class="brief-archive" aria-labelledby="archive">
<h2 id="archive">Archive</h2>
<p class="caption">Every service day the site publishes keeps its brief. When a day is rebuilt with a fix, its brief is rewritten with the corrected numbers.</p>
<ol class="archive-list">
{#each days as d}
<li><a href="/brief/{d.day}"><span class="when">{d.short_label}</span><span class="what">{d.headline}{#if d.ghost_lead}<small>Most ghosts: {d.ghost_lead}</small>{/if}</span>{#if d.flags > 0}<span class="flag">{d.flags} {d.flags === 1 ? 'flag' : 'flags'}</span>{/if}</a></li>
{/each}
</ol>
</section>

{/if}
