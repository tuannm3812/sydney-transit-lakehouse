<script>
	// One service day of the daily brief (gold/brief.py, D-091): the
	// summary as the page's heading, then ghost routes, bunching and the
	// data-quality flags. Every sentence was written by fixed templates
	// when the extract was published; this component only lays them out.
	export let rows = [];
	// Newer and older days in the archive, for the links at the foot.
	export let newer = null;
	export let older = null;

	const pick = (section) =>
		[...rows].filter((r) => r.section === section).sort((a, b) => a.item - b.item);
	$: summary = pick('summary')[0];
	$: ghosts = pick('ghosts');
	$: bunching = pick('bunching');
	$: quality = pick('quality');
	$: clean = quality.length === 1 && quality[0].headline === 'No data-quality flags';
	$: ranked = (items) => items.length > 1 || !/^No /.test(items[0]?.headline ?? '');
</script>

{#if summary}
	<div class="lede brief-lede">
		<span class="eyebrow">Daily brief · {summary.day_label}</span>
		<h1 class="question">{summary.headline}</h1>
		<p class="context">{summary.body}</p>
	</div>

	<p class="edition">
		<span>Written from fixed templates over the published tables, no AI.</span>
		<a href="/about#how-a-trip-is-judged">How trips are classified</a>
	</p>

	{#if !clean}
		<p class="notice" role="status">
			<b>{quality.length} data-quality {quality.length === 1 ? 'flag' : 'flags'} on this day.</b>
			Read them before quoting the routes below. <a href="#data-quality">See the flags</a>.
		</p>
	{/if}

	<section class="brief-section" aria-labelledby="ghost-routes">
		<h2 id="ghost-routes">Ghost trips</h2>
		{#if ranked(ghosts)}
			<p class="caption">The routes with the most ghost trips, of routes with 10 or more checked trips.</p>
		{/if}
		<ol class="brief-items" class:single={!ranked(ghosts)}>
			{#each ghosts as g}
				<li>{#if ranked(ghosts)}<span class="mk">{g.item}</span>{/if}<div><b>{g.headline}</b><p>{g.body}</p></div></li>
			{/each}
		</ol>
		<a class="brief-more" href="/ghosts">All ghost trips</a>
	</section>

	<section class="brief-section" aria-labelledby="bunching">
		<h2 id="bunching">Bunching</h2>
		{#if ranked(bunching)}
			<p class="caption">The routes where two vehicles ran together at 3 or more stops most often.</p>
		{/if}
		<ol class="brief-items" class:single={!ranked(bunching)}>
			{#each bunching as b}
				<li>{#if ranked(bunching)}<span class="mk">{b.item}</span>{/if}<div><b>{b.headline}</b><p>{b.body}</p></div></li>
			{/each}
		</ol>
		<a class="brief-more" href="/bunching">The bunching radar</a>
	</section>

	<section class="brief-section" aria-labelledby="data-quality">
		<h2 id="data-quality">Data quality</h2>
		{#if clean}
			<p class="notice ok"><b>{quality[0].headline}.</b> {quality[0].body}</p>
		{:else}
			<ol class="brief-items flags">
				{#each quality as q}
					<li><span class="mk">!</span><div><b>{q.headline}</b><p>{q.body}</p></div></li>
				{/each}
			</ol>
		{/if}
		<a class="brief-more" href="/quality">{newer ? 'The data quality page' : 'Every check of the latest build'}</a>
	</section>

	{#if newer || older}
		<nav class="brief-pager" aria-label="Other days">
			{#if older}<a href="/brief/{older.day}" rel="prev"><span>Day before</span><b>{older.short_label}</b></a>{:else}<span></span>{/if}
			{#if newer}<a href="/brief/{newer.day}" rel="next"><span>Day after</span><b>{newer.short_label}</b></a>{/if}
		</nav>
	{/if}
{:else}
	<div class="lede">
		<span class="eyebrow">Daily brief</span>
		<h1 class="question">No brief for this day.</h1>
		<p class="context">The site only keeps briefs for the service days it publishes. <a href="/brief">See the latest brief and the archive</a>.</p>
	</div>
{/if}

<style>
	.brief-section {
		margin: 2rem 0 0;
		max-width: 720px;
	}
	.brief-section h2 {
		margin: 0 0 0.35rem;
	}
	.brief-items {
		display: grid;
		gap: 0.9rem;
		margin: 0.75rem 0 0.5rem;
		padding: 0;
		list-style: none;
	}
	.brief-items li {
		display: grid;
		grid-template-columns: 1.6rem minmax(0, 1fr);
		gap: 0.75rem;
		align-items: start;
	}
	.brief-items.single li {
		grid-template-columns: minmax(0, 1fr);
	}
	.brief-items .mk {
		display: grid;
		place-items: center;
		width: 1.6rem;
		height: 1.6rem;
		border-radius: 50%;
		background: var(--press);
		color: var(--card, #fff);
		font-size: 0.85rem;
		font-weight: 700;
		font-variant-numeric: tabular-nums;
	}
	.brief-items.flags .mk {
		background: var(--watch);
	}
	.brief-items b {
		color: var(--ink);
	}
	.brief-items p {
		margin: 0.2rem 0 0;
		color: var(--ink-2);
		line-height: 1.55;
	}
	.brief-more {
		font-size: 0.9rem;
		font-weight: 500;
		color: var(--press);
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}
	.brief-pager {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 0.75rem;
		max-width: 720px;
		margin: 2.5rem 0 0;
	}
	.brief-pager a {
		display: grid;
		gap: 0.15rem;
		padding: 12px 16px;
		border: 1px solid var(--line);
		text-decoration: none;
		color: var(--muted);
		font-size: 0.85rem;
	}
	.brief-pager a[rel='next'] {
		text-align: right;
	}
	.brief-pager a b {
		color: var(--press);
		font-size: 1rem;
	}
	.brief-pager a:hover,
	.brief-pager a:focus-visible {
		border-color: var(--press);
	}
</style>
