---
title: Daily brief
hide_title: true
hide_toc: true
---

<!-- One service day of the daily brief (D-091); index.md lists them. -->

```sql day_rows
select *
from transit.briefs
where day = '${params.day}'
```

```sql archive
select distinct day, short_label
from transit.briefs
order by day desc
```

<script>
  import { page } from '$app/stores';
  $: days = Array.from(archive ?? []);
  $: at = days.findIndex((d) => d.day === $page.params.day);
</script>

<BriefDay rows={Array.from(day_rows)} newer={at > 0 ? days[at - 1] : null} older={at >= 0 && at < days.length - 1 ? days[at + 1] : null} />

<p class="brief-back"><a href="/brief">Latest brief and the archive</a></p>
