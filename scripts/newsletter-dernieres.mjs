// Écrit newsletter/dernieres.json : les trois dernières lettres de la newsletter
// (et newsletter/toutes.json : la liste complète pour /productions/, voir plus bas)
// Substack (newsletter.tristan.pro), pour le bloc « Abonnez-vous » de l'accueil.
// Images copiées dans newsletter/img/ : la page ne charge rien depuis Substack
// (règle du site : aucun domaine tiers). Lancé par le workflow « Newsletter ·
// dernières lettres ». Idempotent : rien ne change si aucune lettre n'est parue.
//   node scripts/newsletter-dernieres.mjs
import { mkdir, readdir, readFile, rm, writeFile } from 'node:fs/promises';

const FEED = 'https://newsletter.tristan.pro/feed';
const N = 3;

const res = await fetch(FEED, { headers: { 'user-agent': 'tristan.pro (newsletter-dernieres)' } });
if (!res.ok) throw new Error(`Flux Substack : HTTP ${res.status}`);
const xml = await res.text();

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', hellip: '…', rsquo: '’', lsquo: '‘', laquo: '«', raquo: '»', ndash: '–', mdash: '—' };
const decode = (s) => s
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
  .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
  .replace(/&([a-z]+);/gi, (m, n) => ENT[n] ?? m)
  .trim();
const tag = (item, name) => { const m = item.match(new RegExp(`<${name}[^>]*>([\\s\\S]*?)</${name}>`)); return m ? decode(m[1]) : ''; };

// « Coming soon » : la lettre d'attente que Substack crée à l'ouverture.
const tous = [...xml.matchAll(/<item>([\s\S]*?)<\/item>/g)].map((m) => m[1])
  .filter((it) => !/^coming soon$/i.test(tag(it, 'title')));
const items = tous.slice(0, N);

await mkdir('newsletter/img', { recursive: true });
const lettres = [];
for (const it of items) {
  const url = tag(it, 'link');
  const slug = url.split('/p/')[1]?.replace(/[^a-z0-9-]/gi, '') || String(lettres.length);
  const date = new Date(tag(it, 'pubDate')).toISOString().slice(0, 10);
  let img = null;
  const enc = it.match(/<enclosure url="([^"]+)"/);
  if (enc) {
    // Le CDN de Substack redimensionne à la demande : 600 px de large suffisent.
    const src = enc[1].replace(/&amp;/g, '&').replace(',f_auto,', ',w_600,c_limit,f_jpg,');
    const file = `newsletter/img/${slug}.jpg`;
    try {
      const r = await fetch(src);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      await writeFile(file, Buffer.from(await r.arrayBuffer()));
      img = '/' + file;
    } catch (e) { console.warn(`  image de « ${slug} » non copiée : ${e.message}`); }
  }
  lettres.push({ titre: tag(it, 'title'), resume: tag(it, 'description'), date, url, img });
}

// On ne garde que les images des lettres affichées.
const gardees = new Set(lettres.map((l) => l.img && l.img.split('/').pop()));
for (const f of await readdir('newsletter/img')) if (!gardees.has(f)) await rm(`newsletter/img/${f}`);

await writeFile('newsletter/dernieres.json', JSON.stringify({ lettres }, null, 2) + '\n');
// newsletter/toutes.json : toutes les lettres, pour la liste « Dans la newsletter »
// de /productions/ (30/12/2026). Le flux Substack ne rend que les 20 dernières :
// on fusionne par adresse avec le fichier existant, rien n'en sort tout seul.
// Sans image (le ménage ci-dessus ne garde que celles de l'accueil).
// HORS_LISTE : lettres qui ont déjà leur carte sur /productions/ (Perplexity,
// Google santé, Promptomètre) ou qui ne sont pas des enquêtes.
const HORS_LISTE = new Set([
  'presidentielle-quand-perplexity-puise',
  'on-fait-tous-confiance-aux-apercus',
  'je-lance-le-promptometre',
  'deux-signatures-inquisition',
  'le-monde-vu-par-midjourney',
]);
const slugDe = (url) => (url.split('/p/')[1] || '').replace(/[^a-z0-9-]/gi, '');
let anciennes = [];
try { anciennes = JSON.parse(await readFile('newsletter/toutes.json', 'utf8')).lettres || []; } catch {}
const parUrl = new Map(anciennes.map((l) => [l.url, l]));
for (const it of tous) {
  const url = tag(it, 'link');
  parUrl.set(url, { titre: tag(it, 'title'), resume: tag(it, 'description'), date: new Date(tag(it, 'pubDate')).toISOString().slice(0, 10), url });
}
const toutes = [...parUrl.values()].filter((l) => !HORS_LISTE.has(slugDe(l.url)))
  .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0));
await writeFile('newsletter/toutes.json', JSON.stringify({ lettres: toutes }, null, 2) + '\n');
console.log(`✓ toutes.json : ${toutes.length} lettres`);

// Même liste dans llms.txt (lu par les IA), entre le titre ci-dessous et le « ## » suivant.
const TITRE = '## Enquêtes parues dans la newsletter';
const llms = await readFile('llms.txt', 'utf8');
if (llms.includes(TITRE)) {
  const bloc = `${TITRE}\n\n` + toutes.map((l) => `- [${l.titre}](${l.url}): ${l.date.split('-').reverse().join('/')}.${l.resume ? ' ' + l.resume : ''}`).join('\n') + '\n\n';
  const debut = llms.indexOf(TITRE);
  const suite = llms.indexOf('\n## ', debut + TITRE.length);
  await writeFile('llms.txt', llms.slice(0, debut) + bloc + (suite < 0 ? '' : llms.slice(suite + 1)));
}

for (const l of lettres) console.log(`✓ ${l.date} « ${l.titre} »${l.img ? '' : ' (sans image)'}`);
