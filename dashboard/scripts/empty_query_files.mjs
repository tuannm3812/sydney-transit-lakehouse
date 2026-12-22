// Give every page without queries an empty query file.
//
//   node scripts/empty_query_files.mjs build
//
// Evidence's client asks each page for
// /api/<md5 of the route>/<md5 of its params>/all-queries.json, but the
// build writes that file only for pages that run queries. On the pages
// that run none (Map replay, the case studies) the request answered the
// site's 404 page, an error in every visitor's console. An empty object
// is what such a page's file would hold. A page that has its file is
// left alone.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

const build = process.argv[2];
if (!build || !existsSync(join(build, 'api'))) {
	console.error('usage: node scripts/empty_query_files.mjs <build dir>');
	process.exit(2);
}
const md5 = (s) => createHash('md5').update(s).digest('hex');
const NO_PARAMS = md5('');

// Every page's route, as Evidence hashes it: pages/stories/x.md is
// /stories/x, pages/brief/index.md is /brief, pages/brief/[day].md is
// /brief/[day].
function routes(dir, base = dir) {
	return readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
		const path = join(dir, e.name);
		if (e.isDirectory()) return routes(path, base);
		if (!e.name.endsWith('.md')) return [];
		const parts = relative(base, path).slice(0, -3).split(sep);
		if (parts.at(-1) === 'index') parts.pop();
		return ['/' + parts.join('/')];
	});
}

let written = 0;
for (const route of routes('pages')) {
	const dir = join(build, 'api', md5(route));
	if (existsSync(dir) && readdirSync(dir).some((d) => existsSync(join(dir, d, 'all-queries.json'))))
		continue;
	mkdirSync(join(dir, NO_PARAMS), { recursive: true });
	writeFileSync(join(dir, NO_PARAMS, 'all-queries.json'), '{}');
	console.log(`empty query file: ${route}`);
	written += 1;
}
console.log(`${written} empty query files written`);
