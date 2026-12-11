<script>
	import '@evidence-dev/tailwind/fonts.css';
	import '../app.css';
	import { EvidenceDefaultLayout } from '@evidence-dev/core-components';
	export let data;
</script>

<!--
  Site design (dashboard/DESIGN.md). Layout concept: a transit
  departure board read in daylight: a slate ink on a faint blue-grey
  ground, one blue for what you can press, TfNSW mode colours only on
  mode data, Viridis for every other data colour.
-->
<a class="skip-link" href="#evidence-main-article">Skip to content</a>

<EvidenceDefaultLayout
	{data}
	title="Sydney timetable honesty"
	githubRepo="https://github.com/tuannm3812/sydney-transit-lakehouse"
	homePageName="Overview"
	maxWidth={1180}
	hideTOC={true}
>
	<slot slot="content" />
</EvidenceDefaultLayout>

<style>
	@font-face {
		font-family: 'Google Sans';
		src: url('/fonts/GoogleSans-Regular.woff2') format('woff2');
		font-weight: 400;
		font-display: swap;
	}
	@font-face {
		font-family: 'Google Sans';
		src: url('/fonts/GoogleSans-Bold.woff2') format('woff2');
		font-weight: 700;
		font-display: swap;
	}

	:global(:root) {
		--ink: #14222d;
		--ink-2: #2a3843;
		--muted: #5b6a76;
		--line: #dce3e8;
		--ground: #f3f6f8;
		--card: #ffffff;
		--press: #32658a;
		--done: #2e6b66;
		--done-ground: #e8f2f0;
		--watch: #896521;
		--watch-ground: #f6efe0;
		--font-ui: 'Google Sans', 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
		/* Evidence's own controls read these */
		--ui-font-family: var(--font-ui);
		--ui-font-family-compact: var(--font-ui);
	}
	:global(html[data-theme='dark']) {
		--ink: #eef3f6;
		--ink-2: #d3dde4;
		--muted: #94a4b0;
		--line: #283642;
		--ground: #16212a;
		--card: #0f171e;
		--press: #86b4d8;
		--done: #7cc3bb;
		--done-ground: #17302d;
		--watch: #d9b464;
		--watch-ground: #2c2617;
		color-scheme: dark;
	}

	:global(body),
	:global(article),
	:global(.markdown) {
		font-family: var(--font-ui);
	}
	:global(article h1.title),
	:global(.markdown h1) {
		font-size: 2rem;
		line-height: 1.15;
		letter-spacing: -0.01em;
		text-wrap: balance;
		color: var(--ink);
	}
	:global(.markdown h2) {
		font-weight: 700;
		margin-top: 2.75rem;
		padding-top: 1.25rem;
		border-top: 1px solid var(--line);
		font-size: 1.35rem;
		text-wrap: balance;
		color: var(--ink);
	}
	:global(.markdown p),
	:global(.markdown li) {
		max-width: 68ch;
		color: var(--ink-2);
	}
	:global(table) {
		font-variant-numeric: tabular-nums;
	}
	/* Evidence's tables default to about 12.7px; give them body-ish type */
	:global(.markdown .table-container) {
		font-size: 0.875rem;
	}
	:global(.markdown p a),
	:global(.markdown li a),
	:global(.markdown dd a) {
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}
	:global(a:focus-visible),
	:global(button:focus-visible),
	:global(input:focus-visible),
	:global(select:focus-visible),
	:global(summary:focus-visible) {
		outline: 3px solid var(--press);
		outline-offset: 3px;
	}

	.skip-link {
		position: fixed;
		left: 1rem;
		top: 1rem;
		z-index: 1000;
		padding: 0.75rem 1rem;
		border-radius: 8px;
		background: var(--card);
		color: var(--ink);
		box-shadow: 0 0 0 2px var(--press);
		transform: translateY(-200%);
	}
	.skip-link:focus {
		transform: none;
	}

	/* The edition line: which days a page covers, on every page. */
	:global(.edition) {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 0.75rem;
		align-items: baseline;
		margin: 0 0 1.25rem;
		font-size: 0.9rem;
		color: var(--muted);
	}
	:global(.edition b) {
		color: var(--ink);
	}

	/* Audit detail behind a native disclosure. */
	:global(.markdown details) {
		margin: 1rem 0;
		border: 1px solid var(--line);
		border-radius: 10px;
		padding: 0.25rem 1rem;
	}
	:global(.markdown details > summary) {
		cursor: pointer;
		padding: 0.6rem 0;
		font-weight: 700;
		color: var(--press);
	}
	:global(.markdown details[open] > summary) {
		border-bottom: 1px solid var(--line);
		margin-bottom: 0.5rem;
	}
	:global(.caption) {
		font-size: 0.85rem;
		color: var(--muted);
	}
	:global(.figure.attention) {
		background: var(--watch-ground);
	}
	:global(.figure.attention .value) {
		color: var(--watch);
	}

	/* Page opener: an eyebrow naming the product, the question, and one
	   line of context. Used at the top of every page. */
	:global(.lede) {
		display: grid;
		gap: 0.5rem;
		margin: 0.25rem 0 1.5rem;
	}
	:global(.lede .eyebrow) {
		font-size: 0.75rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--press);
	}
	:global(.lede .question) {
		margin: 0;
		font-size: clamp(1.6rem, 1.2rem + 1.6vw, 2.4rem);
		line-height: 1.1;
		font-weight: 700;
		letter-spacing: -0.015em;
		text-wrap: balance;
		color: var(--ink);
	}
	:global(.lede .context) {
		margin: 0;
		max-width: 62ch;
		font-size: 1.05rem;
		line-height: 1.55;
		color: var(--muted);
	}

	/* The headline figures: one row of equal cards. */
	:global(.figures) {
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 0.75rem;
		margin: 1.25rem 0 0.5rem;
	}
	:global(.figures.three) {
		grid-template-columns: repeat(3, minmax(0, 1fr));
	}
	@media (max-width: 760px) {
		:global(.figures),
		:global(.figures.three) {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
	}
	:global(.figure) {
		display: grid;
		align-content: start;
		gap: 0.3rem;
		min-width: 0;
		padding: 0.9rem 1rem 1rem;
		background: var(--ground);
		border-radius: 10px;
	}
	:global(.figure .label) {
		font-size: 0.8rem;
		color: var(--muted);
	}
	:global(.figure .value) {
		font-size: 1.85rem;
		font-weight: 700;
		line-height: 1.1;
		font-variant-numeric: tabular-nums;
		color: var(--ink);
	}
	:global(.figure .note) {
		font-size: 0.8rem;
		font-variant-numeric: tabular-nums;
		color: var(--muted);
	}
	:global(.figure.lead) {
		background: var(--done-ground);
	}
	:global(.figure.lead .value) {
		color: var(--done);
	}

	/* Status chips: state in form as well as colour. */
	:global(.chips) {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin: 0.75rem 0 0;
		padding: 0;
		list-style: none;
	}
	:global(.chip) {
		display: inline-flex;
		align-items: center;
		gap: 0.45rem;
		padding: 0.25rem 0.7rem 0.25rem 0.55rem;
		border: 1px solid var(--line);
		border-radius: 999px;
		font-size: 0.85rem;
		color: var(--ink-2);
	}
	:global(.chip .dot) {
		width: 0.65rem;
		height: 0.65rem;
		border-radius: 50%;
		background: var(--c, var(--muted));
	}
	/* A legend, not a set of filters: no pill outline. */
	:global(.chips.static .chip) {
		border: 0;
		padding: 0;
		margin-right: 0.6rem;
	}
	:global(.figure.other) {
		background: transparent;
		border: 1px dashed var(--line);
	}
	:global(.chip.later) {
		border-style: dashed;
		color: var(--muted);
	}
	:global(.chip.later .dot) {
		background: transparent;
		border: 1.5px solid var(--c, var(--muted));
	}

	/* One quiet notice per page, for scope and caveats. */
	:global(.notice) {
		margin: 1.25rem 0;
		padding: 0.8rem 1rem;
		max-width: 72ch;
		border-left: 3px solid var(--watch);
		background: var(--watch-ground);
		border-radius: 0 8px 8px 0;
		color: var(--ink-2);
		line-height: 1.5;
	}
	:global(.notice b) {
		color: var(--ink);
	}
	/* The replay player is its own page in a frame; give it a real height
	   that still fits a phone screen. */
	:global(.replay-frame) {
		display: block;
		width: 100%;
		height: min(680px, 80vh);
		min-height: 460px;
		border: 1px solid var(--line);
		border-radius: 10px;
		background: var(--ground);
	}
	/* All checks passed: the same shape on the teal "done" ground. */
	:global(.notice.ok) {
		border-left-color: var(--done);
		background: var(--done-ground);
	}

	/* Glossary as a definition grid instead of a bullet list. */
	:global(.terms) {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
		gap: 0.75rem 1.5rem;
		margin: 1rem 0;
	}
	:global(.terms div) {
		min-width: 0;
	}
	:global(.terms dt) {
		font-weight: 700;
		color: var(--ink);
	}
	:global(.terms dd) {
		margin: 0.2rem 0 0;
		color: var(--ink-2);
		line-height: 1.5;
	}

	/* Page links on the overview. */
	:global(.next) {
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 0.75rem;
		margin: 1rem 0;
	}
	:global(.next a) {
		display: grid;
		gap: 0.25rem;
		padding: 0.9rem 1rem;
		border: 1px solid var(--line);
		border-radius: 10px;
		text-decoration: none;
		color: var(--ink-2);
		transition: border-color 0.15s ease;
	}
	:global(.next a:hover),
	:global(.next a:focus-visible) {
		border-color: var(--press);
	}
	:global(.next a b) {
		color: var(--press);
	}

	/* Report card (home page, sample A): the answer, then the evidence. */
	:global(.lede .answer) {
		display: block;
		color: var(--press);
	}
	:global(.lede.report .context a) {
		white-space: nowrap;
	}
	:global(.verdict) {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1.3fr);
		gap: 1rem 2rem;
		align-items: center;
		margin: 0.5rem 0 1rem;
		padding: 1.25rem 1.5rem;
		border-radius: 12px;
		background: var(--done-ground);
	}
	:global(.verdict .big) {
		display: grid;
		gap: 0.2rem;
	}
	:global(.verdict .big .value) {
		font-size: clamp(3rem, 2rem + 4vw, 4.75rem);
		font-weight: 700;
		line-height: 1;
		letter-spacing: -0.03em;
		font-variant-numeric: tabular-nums;
		color: var(--done);
	}
	:global(.verdict .big .label) {
		font-size: 1rem;
		color: var(--ink-2);
	}
	:global(.verdict .rest-title) {
		margin: 0 0 0.4rem;
		font-weight: 700;
		color: var(--ink);
	}
	:global(.verdict dl) {
		display: grid;
		gap: 0.3rem;
		margin: 0;
	}
	:global(.verdict dl div) {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		padding-bottom: 0.3rem;
		border-bottom: 1px solid color-mix(in srgb, var(--done) 25%, transparent);
	}
	:global(.verdict dt) {
		color: var(--ink-2);
	}
	:global(.verdict dd) {
		margin: 0;
		font-weight: 700;
		font-variant-numeric: tabular-nums;
		color: var(--ink);
	}
	:global(.verdict .finding) {
		grid-column: 1 / -1;
		margin: 0;
		max-width: none;
		padding-top: 0.75rem;
		border-top: 1px solid color-mix(in srgb, var(--done) 25%, transparent);
		color: var(--ink);
	}
	@media (max-width: 640px) {
		:global(.verdict) {
			grid-template-columns: minmax(0, 1fr);
			padding: 1rem;
		}
	}

	/* The mode table with one square per service day. */
	:global(.table-scroll) {
		overflow-x: auto;
		max-width: 100%;
	}
	:global(table.modes) {
		width: 100%;
		border-collapse: collapse;
		font-size: 0.95rem;
	}
	:global(table.modes th),
	:global(table.modes td) {
		padding: 0.6rem 0.75rem 0.6rem 0;
		border-bottom: 1px solid var(--line);
		text-align: left;
		white-space: nowrap;
		color: var(--ink-2);
	}
	:global(table.modes thead th) {
		font-size: 0.8rem;
		font-weight: 400;
		color: var(--muted);
	}
	:global(table.modes tbody th) {
		font-weight: 700;
		color: var(--ink);
	}
	:global(table.modes .num) {
		text-align: right;
	}
	:global(table.modes .strong) {
		font-weight: 700;
		color: var(--ink);
	}
	:global(table.modes tr.worst) {
		background: var(--watch-ground);
	}
	:global(table.modes tr.worst th) {
		padding-left: 0.5rem;
	}
	:global(.chip-dot) {
		display: inline-block;
		width: 0.7rem;
		height: 0.7rem;
		margin-right: 0.5rem;
		border-radius: 50%;
		background: var(--c);
	}
	:global(.squares) {
		display: inline-flex;
		gap: 3px;
	}
	:global(.sq) {
		display: inline-block;
		width: 0.95rem;
		height: 0.95rem;
		border-radius: 3px;
	}
	/* Viridis steps, few to many: light to dark on a light page, dark to
	   light on a dark one, so the worst days stand out in both. */
	:global(.sq.s0) { background: #fde725; }
	:global(.sq.s1) { background: #7ad151; }
	:global(.sq.s2) { background: #22a884; }
	:global(.sq.s3) { background: #2a788e; }
	:global(.sq.s4) { background: #414487; }
	:global(.sq.s5) { background: #440154; }
	:global(html[data-theme='dark'] .sq.s0) { background: #3b2a55; }
	:global(html[data-theme='dark'] .sq.s1) { background: #414487; }
	:global(html[data-theme='dark'] .sq.s2) { background: #2a788e; }
	:global(html[data-theme='dark'] .sq.s3) { background: #22a884; }
	:global(html[data-theme='dark'] .sq.s4) { background: #7ad151; }
	:global(html[data-theme='dark'] .sq.s5) { background: #fde725; }
	@media (max-width: 600px) {
		:global(table.modes .wide) {
			display: none;
		}
		:global(.sq) {
			width: 0.7rem;
			height: 0.7rem;
		}
		:global(.squares) {
			gap: 2px;
		}
	}
	:global(.caption.key) {
		display: flex;
		flex-wrap: wrap;
		gap: 0.3rem 0.9rem;
		align-items: center;
	}
	:global(.key-item) {
		display: inline-flex;
		gap: 0.35rem;
		align-items: center;
	}
	:global(.key-item .sq) {
		width: 0.75rem;
		height: 0.75rem;
	}

	/* Two findings side by side, stacked on a phone. */
	:global(.pair) {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 0 2rem;
	}
	@media (max-width: 860px) {
		:global(.pair) {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	/* A column chart drawn in HTML: one column per service day. */
	:global(.columns) {
		display: grid;
		grid-auto-flow: column;
		grid-auto-columns: minmax(0, 1fr);
		gap: 4px;
		height: 230px;
		margin-top: 0.5rem;
	}
	:global(.col) {
		display: grid;
		grid-template-rows: auto 1fr auto;
		align-items: end;
		min-width: 0;
		text-align: center;
	}
	:global(.col-value) {
		font-size: 0.7rem;
		font-variant-numeric: tabular-nums;
		color: var(--muted);
	}
	:global(.col-bar) {
		display: block;
		align-self: end;
		border-radius: 3px 3px 0 0;
		background: #b9c0c7;
	}
	:global(.col.worst .col-bar) {
		background: #414487;
	}
	:global(html[data-theme='dark'] .col-bar) {
		background: #46525d;
	}
	:global(html[data-theme='dark'] .col.worst .col-bar) {
		background: #fde725;
	}
	:global(.col.worst .col-value) {
		font-weight: 700;
		color: var(--ink);
	}
	:global(.col-label) {
		padding-top: 0.3rem;
		font-size: 0.7rem;
		line-height: 1.2;
		color: var(--muted);
	}

	/* Ranked horizontal bars drawn in HTML. */
	:global(ol.bars) {
		display: grid;
		gap: 0.4rem;
		margin: 0.75rem 0 1.5rem;
		padding: 0;
		list-style: none;
		max-width: 760px;
	}
	:global(ol.bars li) {
		display: grid;
		grid-template-columns: 4rem minmax(0, 1fr) 4rem;
		gap: 0.75rem;
		align-items: center;
		max-width: none;
	}
	:global(.bar-label) {
		font-weight: 700;
		color: var(--ink);
	}
	:global(.bar-track) {
		height: 0.9rem;
	}
	:global(.bar) {
		display: block;
		height: 100%;
		border-radius: 3px;
		background: var(--c, var(--press));
	}
	:global(.bar-value) {
		text-align: right;
		font-variant-numeric: tabular-nums;
		color: var(--ink-2);
	}

	/* Analyst pages (sample B): the filters as one toolbar, figures with
	   a trend line, and charts in a two-column grid. */
	:global(.toolbar) {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 0.5rem;
		align-items: end;
		margin: 0 0 0.5rem;
		padding: 0.6rem 0.75rem 0.75rem;
		border: 1px solid var(--line);
		border-radius: 10px;
		background: var(--ground);
	}
	/* Evidence's dropdowns carry their own uneven margins. */
	:global(.toolbar .inline-block) {
		margin: 0.25rem 0.5rem 0.25rem 0;
	}
	:global(.figure .spark) {
		display: block;
		width: 100%;
		height: 28px;
		margin-top: 0.25rem;
		overflow: visible;
	}
	:global(.figure .spark polyline) {
		fill: none;
		stroke: var(--press);
		stroke-width: 1.75;
		stroke-linejoin: round;
		stroke-linecap: round;
		vector-effect: non-scaling-stroke;
	}
	:global(.figure .spark circle) {
		fill: var(--press);
	}
	:global(.grid2) {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 0.5rem 2rem;
	}
	@media (max-width: 860px) {
		:global(.grid2) {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	@media (max-width: 900px) {
		:global(.next) {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
	}
	@media (max-width: 480px) {
		:global(.next) {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	/* Every table that could outgrow a phone scrolls in its own box. */
	:global(.markdown .table-container) {
		overflow-x: auto;
		max-width: 100%;
	}

	@media (prefers-reduced-motion: reduce) {
		:global(.next a) {
			transition: none;
		}
	}
</style>
