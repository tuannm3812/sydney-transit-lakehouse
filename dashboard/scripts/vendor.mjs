// Copy the map libraries into static/replay-map/vendor/, so the replay
// page is served from the dashboard itself, with no CDN at run time.
// Also copy the results website (website/, D-104), served at /results/.
import { copyFileSync, mkdirSync } from 'node:fs';

const out = 'static/replay-map/vendor';
mkdirSync(out, { recursive: true });
for (const [from, to] of [
  ['node_modules/deck.gl/dist.min.js', 'deck.gl.min.js'],
  ['node_modules/maplibre-gl/dist/maplibre-gl.js', 'maplibre-gl.js'],
  ['node_modules/maplibre-gl/dist/maplibre-gl.css', 'maplibre-gl.css'],
]) {
  copyFileSync(from, `${out}/${to}`);
}
console.log(`map libraries copied to ${out}`);

mkdirSync('static/results', { recursive: true });
copyFileSync('../website/index.html', 'static/results/index.html');
console.log('results website copied to static/results');
