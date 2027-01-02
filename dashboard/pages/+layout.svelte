<script>
	import '@evidence-dev/tailwind/fonts.css';
	import '../app.css';
	import { EvidenceDefaultLayout } from '@evidence-dev/core-components';
	import { page } from '$app/stores';
	export let data;

	// Pages as the progress deck's chapters: a number and a colour each,
	// shown as the section tracker and used for the page's eyebrow and
	// card rules (decks/progress/DESIGN.md, Header).
	const chapters = [
		// One colour for every page (Mike, 12 Dec): the ghost violet. The
		// per-page section colours are retired; the pill's number and name
		// tell the pages apart.
		{ path: '/', name: 'Overview', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/brief', name: 'Daily brief', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/ghosts', name: 'Ghost trips', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/bunching', name: 'Bunching radar', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/punctuality', name: 'Punctuality', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/replay', name: 'Map replay', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/quality', name: 'Data quality', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' },
		{ path: '/about', name: 'About', dark: '#B48FD9', ink: '#482677', pale: '#EDE7F6' }
	];
	$: here = $page.url.pathname.replace(/\/$/, '') || '/';
	// A dated brief (/brief/2026-12-10) is still the Daily brief page,
	// and a case study (/stories/...) is reached from About.
	$: current =
		chapters.find((c) => c.path === here) ??
		(here.startsWith('/stories/')
			? chapters.find((c) => c.path === '/about')
			: undefined) ??
		chapters.find((c) => c.path !== '/' && here.startsWith(c.path + '/')) ??
		chapters[0];

	// On a phone the tracker scrolls sideways: bring the current page's
	// cell into view without moving the page itself.
	function showIfCurrent(node, on) {
		const show = (yes) => {
			if (yes && node.parentElement) {
				node.parentElement.scrollLeft = Math.max(0, node.offsetLeft - 16);
			}
		};
		show(on);
		return { update: show };
	}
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
	hideSidebar={true}
	hideBreadcrumbs={true}
	builtWithEvidence={false}
>
	<div slot="content" class="chapter" style="--chapter-light: {current.ink}; --chapter-dark: {current.dark}; --chapter-pale: {current.pale}">
		<nav class="tracker" aria-label="Sections">
			{#each chapters as c, i}
				<a href={c.path} class:on={c === current} use:showIfCurrent={c === current} aria-current={c === current ? 'page' : undefined}
					style="--cl: {c.ink}; --cd: {c.dark}; --p: {c.pale}" title={c.name}><span class="n">{i + 1}</span><span class="t">{c.name}</span></a>
			{/each}
		</nav>
		<slot />
		<footer class="site-footer">
			<p>An independent UTS capstone project using Transport for NSW open data. Not an official Transport for NSW service. <a href="/results/index.html">Results in one page</a>, <a href="https://github.com/tuannm3812/sydney-transit-lakehouse">Source code</a></p>
			<p>Data: <a href="https://opendata.transport.nsw.gov.au/">Transport for NSW Open Data Hub</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Mode symbols © State of New South Wales (Transport for NSW), <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>. Map tiles © Stadia Maps, © OpenMapTiles, © OpenStreetMap contributors.</p>
		</footer>
	</div>
</EvidenceDefaultLayout>

<style>
	/* Google Sans Flex (SIL OFL, Google Fonts): the face of the Google
	   research pages Mike pointed at (12 Dec). Latin subset, three weights. */
	@font-face {
		font-family: 'Google Sans Flex';
		src: url('/fonts/GoogleSansFlex-400.woff2') format('woff2');
		font-weight: 400;
		font-display: swap;
	}
	@font-face {
		font-family: 'Google Sans Flex';
		src: url('/fonts/GoogleSansFlex-500.woff2') format('woff2');
		font-weight: 500;
		font-display: swap;
	}
	@font-face {
		font-family: 'Google Sans Flex';
		src: url('/fonts/GoogleSansFlex-700.woff2') format('woff2');
		font-weight: 700;
		font-display: swap;
	}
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
		--ink: #1b2430;
		--ink-2: #2a3540;
		--muted: #5a6370;
		--line: #d8dee3;
		--ground: #f4f5f6;
		--amber: #d98e04;
		--amber-ground: #fbf1dc;
		--mark: #b8452e;
		--tk-ground: #f6f1e5;
		--tk-rule: #b89245;
		--ghost: #482677;
		--card: #ffffff;
		--press: #482677;
		--done: #2e6b66;
		--done-ground: #e8f2f0;
		--watch: #896521;
		--watch-ground: #f6efe0;
		--font-ui: 'Google Sans Flex', 'Google Sans', 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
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
		--press: #b48fd9;
		--done: #7cc3bb;
		--done-ground: #17302d;
		--watch: #d9b464;
		--watch-ground: #2c2617;
		--amber: #f0a92a;
		--amber-ground: #33270f;
		--mark: #e0745f;
		--tk-ground: #2a2416;
		--tk-rule: #b89245;
		--ghost: #5b3a8c;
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
		margin-top: 32px;
		margin-bottom: 8px;
		padding-top: 16px;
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
		padding: 14px 16px;
		background: var(--ground);
		border-radius: 0;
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
	/* Teal means passed (deck rule), so a lead figure is not teal: it is
	   the same card, its value a little larger. */
	:global(.figure.lead .value) {
		font-size: 2.1rem;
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
		border-radius: 0;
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

	/* Daily brief archive (pages/brief): one line per service day, the
	   newest first, with its data-quality flags counted. */
	:global(.brief-archive) {
		max-width: 720px;
		margin: 2.75rem 0 0;
	}
	:global(.archive-list) {
		margin: 0.75rem 0 0;
		padding: 0;
		list-style: none;
		border-top: 1px solid var(--line);
	}
	:global(.archive-list a) {
		display: grid;
		grid-template-columns: 7.5rem minmax(0, 1fr) auto;
		gap: 0.75rem;
		align-items: baseline;
		padding: 0.7rem 0.25rem;
		border-bottom: 1px solid var(--line);
		text-decoration: none;
		color: var(--ink-2);
	}
	:global(.archive-list a:hover),
	:global(.archive-list a:focus-visible) {
		background: var(--ground);
	}
	:global(.archive-list .when) {
		font-weight: 700;
		color: var(--press);
		font-variant-numeric: tabular-nums;
	}
	:global(.archive-list .what small) {
		display: block;
		font-size: 0.82rem;
		color: var(--muted);
	}
	:global(.archive-list .flag) {
		padding: 0.05rem 0.55rem;
		border-radius: 999px;
		background: var(--watch-ground);
		color: var(--watch);
		font-size: 0.8rem;
		white-space: nowrap;
	}
	:global(.brief-back) {
		margin: 1.5rem 0 0;
		font-size: 0.9rem;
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
		padding: 14px 16px;
		border: 1px solid var(--line);
		border-top: 3px solid var(--c, var(--line));
		text-decoration: none;
		color: var(--ink-2);
		transition: border-color 0.15s ease;
	}
	:global(.next a:hover),
	:global(.next a:focus-visible) {
		border-color: var(--press);
	}
	:global(.next a b) {
		display: flex;
		align-items: center;
		gap: 0.35rem;
		min-height: 1.5rem;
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
		padding: 14px 16px;
		border-top: 3px solid var(--chapter, var(--ink));
		background: var(--ground);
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
		color: var(--ink);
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
		border-bottom: 1px solid var(--line);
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
		border-top: 1px solid var(--line);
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
		padding: 7px 8px;
		border-bottom: 1px solid var(--line);
		text-align: left;
		white-space: nowrap;
		color: var(--ink-2);
	}
	:global(table.modes th:first-child),
	:global(table.modes td:first-child) {
		padding-left: 10px;
	}
	:global(table.modes th:last-child),
	:global(table.modes td:last-child) {
		padding-right: 0;
	}
	:global(table.modes thead th) {
		font-size: 0.85rem;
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
		background: var(--amber-ground);
		box-shadow: inset 3px 0 0 var(--amber);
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
	:global(.sq.s0) { background: #b5de2b; }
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
		gap: 0 32px;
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
		background: var(--amber);
	}
	:global(html[data-theme='dark'] .col-bar) {
		background: #46525d;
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
	}
	:global(ol.bars li) {
		display: grid;
		grid-template-columns: 4rem minmax(0, 1fr) 4.5rem;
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

	/* Section tracker, as in the deck header: numbered cells with a rule
	   above; the current page has a thick rule in its colour on a pale
	   fill. Names show on wide screens only. */
	/* Chapter colours: the deck ink on a light page, a lighter tint of
	   it on a dark one, so the names stay readable. */
	:global(.chapter) {
		--chapter: var(--chapter-light);
	}
	:global(.tracker a) {
		--c: var(--cl);
	}
	:global(html[data-theme='dark'] .chapter) {
		--chapter: var(--chapter-dark);
	}
	:global(html[data-theme='dark'] .tracker a) {
		--c: var(--cd);
	}
	:global(.tracker) {
		display: flex;
		flex-wrap: wrap;
		gap: 4px;
		margin: -8px 0 24px;
		padding-bottom: 8px;
		border-bottom: 1px solid var(--line);
	}
	:global(.tracker a) {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		min-height: 36px;
		padding: 0 0.6rem;
		border-top: 2px solid var(--line);
		font-size: 0.8rem;
		text-decoration: none;
		color: var(--muted);
	}
	:global(.tracker a .n) {
		font-weight: 700;
		font-variant-numeric: tabular-nums;
	}
	:global(.tracker a:hover) {
		border-top-color: var(--c);
		color: var(--ink);
	}
	:global(.tracker a.on) {
		border-top: 4px solid var(--c);
		background: var(--p);
		color: var(--c);
		font-weight: 700;
	}
	:global(html[data-theme='dark'] .tracker a.on) {
		background: transparent;
	}
	@media (max-width: 760px) {
		:global(.tracker) {
			flex-wrap: nowrap;
			overflow-x: auto;
			scrollbar-width: none;
			margin-inline: -16px;
			padding-inline: 16px;
		}
		:global(.tracker a) {
			flex: none;
			white-space: nowrap;
		}
	}
	/* The page's chapter colour on its eyebrow and card rules. */
	:global(.chapter .lede .eyebrow) {
		display: inline-flex;
		align-items: center;
		gap: 0.45rem;
		color: var(--chapter);
	}
	:global(.chapter .figure) {
		border-top: 3px solid var(--chapter);
		border-radius: 0;
	}

	/* Takeaway band (deck .tkb): pale yellow, a gold rule, red numbered
	   markers on the points. */
	:global(.takeaway) {
		margin: 16px 0 24px;
		padding: 14px 16px;
		background: var(--tk-ground);
		border-left: 3px solid var(--tk-rule);
	}
	:global(.takeaway .tk-label) {
		display: block;
		margin-bottom: 0.4rem;
		font-size: 0.72rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--tk-rule);
	}
	:global(.takeaway ol) {
		display: grid;
		gap: 0.5rem;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	:global(.takeaway li) {
		display: grid;
		grid-template-columns: 1.5rem minmax(0, 1fr);
		gap: 0.5rem;
		align-items: start;
		max-width: none;
		color: var(--ink);
	}
	:global(.takeaway .mk) {
		display: inline-grid;
		place-items: center;
		width: 1.25rem;
		height: 1.25rem;
		margin-top: 0.1rem;
		border-radius: 50%;
		background: var(--mark);
		color: #fff;
		font-size: 0.72rem;
		font-weight: 700;
		line-height: 1;
	}

	/* The ghost, as drawn in the progress deck: filled for never seen,
	   outlined for vanished. */
	:global(.ghost) {
		display: inline-block;
		width: 0.95em;
		height: 1.05em;
		vertical-align: -0.2em;
		flex: none;
	}
	:global(.chapter .ghost) {
		color: var(--chapter);
	}
	:global(.figure .label .ghost) {
		margin-right: 0.3rem;
	}

	/* Evidence's fixed top bar is 90% white with a blur, so headings and
	   the dark tiles showed through it while scrolling (Mike, 12 Dec:
	   "overlap header"). Make it solid in both themes. */
	:global(header.fixed) {
		background-color: var(--base-100) !important;
		backdrop-filter: none !important;
	}

	/* Footer holds only what the header and the chapter tracker do not:
	   the disclaimer, the source link and the credits. The site name,
	   page links and GitHub icon already sit at the top (Mike, 12 Dec:
	   header and footer overlapped). */
	:global(.site-footer) {
		display: grid;
		gap: 6px;
		margin-top: 48px;
		padding: 16px 0 8px;
		border-top: 1px solid var(--line);
		font-size: 0.8rem;
		color: var(--muted);
	}
	:global(.site-footer a) {
		color: var(--ink-2);
	}
	:global(.site-footer p) {
		margin: 0;
		max-width: none;
	}

	/* Evidence's tables: body-size text and the deck's cell padding,
	   so a right-aligned number never touches the next column's text. */
	:global(.markdown .table-container th),
	:global(.markdown .table-container td) {
		font-size: 14px;
		padding: 5px 8px !important;
	}

	/* Home page (Sample D, Mike 12 Dec): a hero with the 1,000-dot
	   picture, then a 12-column bento of tiles sized by importance.
	   Rounded tiles, grey ground, colour only with a meaning: amber for
	   the value to look at, purple for ghosts. */
	:global(.hero) {
		display: flex;
		flex-wrap: wrap;
		gap: 32px 56px;
		align-items: center;
		margin: 8px 0 56px;
	}
	:global(.hero-text) {
		flex: 1 1 360px;
		display: grid;
		gap: 16px;
	}
	:global(.hero h1) {
		margin: 0;
		font-weight: 700;
		font-size: clamp(2.6rem, 1.6rem + 3.6vw, 4.25rem);
		line-height: 1.02;
		letter-spacing: -0.03em;
		color: var(--ink);
	}
	:global(.hero-answer) {
		margin: 0;
		font-size: 1.35rem;
		line-height: 1.4;
		color: var(--ink-2);
	}
	:global(.hero-answer b) {
		color: var(--ink);
	}
	:global(.hero-meta) {
		margin: 0;
		color: var(--muted);
	}
	:global(.hero-picture) {
		flex: 1 1 480px;
		display: grid;
		gap: 16px;
		margin: 0;
	}
	:global(.hero-picture figcaption) {
		font-size: 0.95rem;
		color: var(--muted);
	}
	:global(.hero-picture > svg) {
		width: 100%;
		height: auto;
		display: block;
	}
	:global(.dot-ran) { fill: #c9d4de; }
	:global(.dot-cancelled) { fill: var(--amber); }
	:global(.dot-ghost path) { fill: var(--ghost); stroke: var(--ghost); stroke-width: 1.4; stroke-linejoin: round; }
	:global(html[data-theme='dark'] .dot-ghost path) { fill: #b48fd9; stroke: #b48fd9; }
	:global(html[data-theme='dark'] .dot-ran) { fill: #34424e; }
	:global(.hero-key) {
		display: flex;
		flex-wrap: wrap;
		gap: 8px 28px;
		margin: 0;
		padding: 0;
		list-style: none;
		color: var(--ink-2);
	}
	:global(.hero-key li) {
		display: flex;
		align-items: center;
		gap: 8px;
		max-width: none;
	}
	:global(.hero-key b) {
		color: var(--ink);
	}
	:global(.key-dot) {
		width: 12px;
		height: 12px;
		border-radius: 50%;
	}
	:global(.key-dot.ran) { background: #c9d4de; }
	:global(.key-dot.cancelled) { background: var(--amber); }
	:global(.hero-key .ghost) { color: var(--ghost); }
	:global(html[data-theme='dark'] .hero-key .ghost) { color: #b48fd9; }

	:global(.bento) {
		display: grid;
		grid-template-columns: repeat(12, minmax(0, 1fr));
		gap: 20px;
		margin-bottom: 16px;
	}
	:global(.bento .span7) { grid-column: span 7; }
	:global(.bento .span5) { grid-column: span 5; }
	:global(.bento .span4) { grid-column: span 4; }
	:global(.bento .span3) { grid-column: span 3; }
	@media (max-width: 900px) {
		:global(.bento) {
			grid-template-columns: minmax(0, 1fr);
		}
		:global(.bento > *) {
			grid-column: auto !important;
		}
	}
	:global(.tile) {
		display: flex;
		flex-direction: column;
		gap: 16px;
		min-width: 0;
		padding: 28px;
		border-radius: 24px;
		background: var(--ground);
		color: var(--ink-2);
		text-decoration: none;
	}
	:global(.tile h2),
	:global(.tile .h2) {
		margin: 0;
		padding: 0;
		border: 0;
		font-size: 1.75rem;
		line-height: 1.15;
		letter-spacing: -0.015em;
		font-weight: 700;
		color: var(--ink);
	}
	:global(.tile .tile-big) {
		font-size: clamp(1.9rem, 1.2rem + 1.6vw, 2.25rem);
	}
	:global(.tile p) {
		margin: 0;
		max-width: 60ch;
		color: var(--ink-2);
	}
	:global(.tile-eyebrow) {
		display: inline-flex;
		align-items: center;
		gap: 8px;
		font-size: 0.9rem;
		font-weight: 700;
		color: var(--muted);
	}
	:global(.mode-icon) {
		width: 22px;
		height: 22px;
		flex: none;
	}
	:global(.tile-bars) {
		display: flex;
		gap: 6px;
		align-items: flex-end;
		margin-top: auto;
	}
	:global(.tile-bars.hours) {
		gap: 3px;
	}
	:global(.tb) {
		flex: 1 1 0;
		min-width: 0;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 6px;
	}
	:global(.tb-bar) {
		display: block;
		width: 100%;
		max-width: 56px;
		border-radius: 4px 4px 0 0;
		background: #c9d4de;
	}
	:global(html[data-theme='dark'] .tb-bar) {
		background: #3a4955;
	}
	:global(.tb.peak .tb-bar) {
		background: var(--amber);
	}
	:global(.tb-value) {
		min-height: 1.2em;
		font-size: 0.8rem;
		font-weight: 700;
		color: var(--ink);
	}
	:global(.tb-label) {
		min-height: 1.2em;
		font-size: 0.75rem;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
		color: var(--muted);
	}
	:global(.tile.ghosts) {
		background: var(--ghost);
		color: #ede4f6;
	}
	:global(.tile.ghosts h2),
	:global(.tile.ghosts .tile-eyebrow) {
		color: #fff;
	}
	:global(.tile.ghosts) {
		--eye: var(--ghost);
	}
	:global(.tile.ghosts .ghost) {
		width: 20px;
		height: 22px;
		color: #fff;
	}
	:global(.ghost-row) {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
	}
	:global(.ghost path) {
		fill: currentColor;
		stroke: currentColor;
		stroke-width: 1.4;
		stroke-linejoin: round;
	}
	:global(.ghost .eye),
	:global(.dot-ghost .eye) {
		fill: var(--eye, var(--card));
	}
	:global(.ghost.ghost-line .eye) {
		fill: currentColor;
	}
	:global(.ghost.ghost-line path) {
		fill: none;
		stroke-width: 1.6;
	}
	:global(.tile-foot) {
		display: grid;
		gap: 6px;
		margin-top: auto;
		font-size: 0.95rem;
	}
	:global(.tile-foot span) {
		display: flex;
		align-items: center;
		gap: 8px;
	}
	:global(.tile-foot .small) {
		font-size: 0.85rem;
	}
	:global(.tile.ghosts a) {
		color: #fff;
		text-decoration: underline;
	}
	:global(.mode-list) {
		display: flex;
		flex-direction: column;
		margin: auto 0 0;
		padding: 0;
		list-style: none;
	}
	:global(.mode-list li) {
		display: flex;
		align-items: center;
		gap: 12px;
		max-width: none;
		padding: 12px 0;
		border-top: 1px solid var(--line);
		font-size: 1.05rem;
		color: var(--ink);
	}
	:global(.mode-list li:first-child) {
		border-top: 0;
	}
	:global(.mode-list li b) {
		margin-left: auto;
		font-variant-numeric: tabular-nums;
	}
	:global(.mode-list li.worst b) {
		color: var(--amber);
	}
	:global(.tile.route) {
		background: var(--amber-ground);
		justify-content: space-between;
	}
	:global(.tile .route-name) {
		font-size: 4.5rem;
		line-height: 1;
	}
	:global(.tile.dark) {
		min-height: 300px;
		justify-content: flex-end;
		background:
			linear-gradient(90deg, #1b2430 40%, rgba(27, 36, 48, 0) 80%),
			radial-gradient(circle at 78% 30%, rgba(0, 181, 239, 0.35) 0 3px, transparent 4px) 0 0 / 46px 46px,
			radial-gradient(circle at 30% 70%, rgba(246, 137, 31, 0.3) 0 2px, transparent 3px) 0 0 / 38px 38px,
			#1b2430;
		color: #d3dde4;
	}
	:global(.tile.dark .h2),
	:global(.tile.dark .tile-eyebrow) {
		color: #fff;
	}
	:global(.tile-pill) {
		align-self: flex-start;
		margin-top: auto;
		padding: 10px 18px;
		border-radius: 999px;
		background: var(--ink);
		color: var(--card) !important;
		font-weight: 700;
		text-decoration: none !important;
	}
	:global(.tile-button) {
		align-self: flex-start;
		padding: 10px 18px;
		border-radius: 999px;
		background: #fff;
		color: #1b2430;
		font-weight: 700;
	}
	:global(.tile.dark:hover .tile-button),
	:global(.tile.dark:focus-visible .tile-button) {
		background: #b48fd9;
	}

	/* The analysis pages match the home tiles: rounded cards, no rules. */
	:global(.chapter .figure) {
		border-top: 0;
		border-radius: 20px;
		padding: 20px;
	}
	:global(.takeaway) {
		border-left: 0;
		border-radius: 20px;
		padding: 20px 24px;
	}
	:global(.toolbar),
	:global(.markdown details) {
		border-radius: 16px;
	}

	/* Mode symbols in Evidence tables: icon size, not image size. */
	:global(.markdown .table-container td img) {
		width: 20px !important;
		height: 20px !important;
		max-width: none;
	}

	/* Every table that could outgrow a phone scrolls in its own box. */
	:global(.markdown .table-container) {
		overflow-x: auto;
		max-width: 100%;
	}
	/* A hint above a wide table, shown only where it scrolls. */
	:global(.swipe-hint) {
		display: none;
		margin: 0 0 4px;
		font-size: 0.8rem;
		color: var(--muted, #5f6b7a);
	}
	@media (max-width: 640px) {
		:global(.swipe-hint) {
			display: block;
		}
	}

	@media (prefers-reduced-motion: reduce) {
		:global(.next a) {
			transition: none;
		}
	}

	/* Google research-page pass (Mike, 12 Dec; CROSSBOW base, SIMA 2
	   type): medium weight text, calmer headings, narrow text and wide
	   charts, a sticky pill menu, more air between sections. */
	:global(.markdown),
	:global(.markdown p),
	:global(.markdown li) {
		font-weight: 500;
	}
	:global(.markdown p),
	:global(.markdown li) {
		max-width: 720px;
		line-height: 1.55;
	}
	:global(.markdown b),
	:global(.markdown strong) {
		font-weight: 700;
	}
	:global(.markdown h1),
	:global(.markdown h2),
	:global(.markdown h3),
	:global(.hero h1),
	:global(.lede .question),
	:global(.tile h2),
	:global(.tile h3) {
		font-weight: 500 !important;
		letter-spacing: -0.02em;
	}
	:global(.markdown h2:not(.tile h2)) {
		margin-top: 64px;
		padding-top: 24px;
		font-size: 1.6rem;
	}
	/* Evidence sets overflow-x: hidden on <main>, which makes <main> the
	   sticky container, so the menu never stuck and sat over the title.
	   clip keeps the no-sideways-scroll effect without that. min-width
	   0 stops the phone page growing wider than the screen. */
	:global(main) {
		overflow-x: clip !important;
		min-width: 0;
	}
	:global(.tracker) {
		position: sticky;
		top: 48px;
		z-index: 30;
		gap: 6px;
		margin: -8px -4px 28px;
		padding: 10px 4px;
		border-bottom: 1px solid var(--line);
		background: var(--base-100);
	}
	@media (max-width: 760px) {
		:global(.tracker) {
			margin-inline: -16px;
			padding-inline: 16px;
		}
	}
	:global(.tracker a) {
		min-height: 34px;
		padding: 0 14px;
		border: 1px solid var(--line);
		border-radius: 999px;
		font-weight: 500;
	}
	:global(.tracker a:hover) {
		border-color: var(--c);
	}
	:global(.tracker a.on) {
		border: 1px solid var(--c);
		background: var(--p);
		font-weight: 700;
	}
	:global(html[data-theme='dark'] .tracker a.on) {
		background: transparent;
	}
	:global(.hero-actions) {
		display: flex;
		flex-wrap: wrap;
		gap: 10px;
		margin-top: 8px;
	}
	:global(.hero-actions a) {
		display: inline-flex;
		align-items: center;
		min-height: 42px;
		padding: 0 20px;
		border: 1px solid var(--line);
		border-radius: 999px;
		font-weight: 500;
		text-decoration: none;
		color: var(--ink);
	}
	:global(.hero-actions a:hover) {
		border-color: var(--ink);
	}
	:global(.hero-actions a.primary) {
		border-color: var(--ghost);
		background: var(--ghost);
		color: #fff;
	}
	:global(html[data-theme='dark'] .hero-actions a.primary) {
		border-color: #b48fd9;
		background: #b48fd9;
		color: #16212a;
	}
	:global(.cite) {
		max-width: 720px;
		margin: 12px 0 0;
		padding: 14px 16px;
		overflow-x: auto;
		border-radius: 16px;
		background: var(--ground);
		font-size: 0.8rem;
		line-height: 1.5;
		white-space: pre;
	}
</style>
