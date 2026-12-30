// Precompile the JSX sources to plain JS so the browser no longer has to
// download @babel/standalone (~3 MB) and transpile on every visit.
//
//   app.jsx                        →  app.js                 (tristan.pro)
//   complorama/episode-visual.jsx  →  complorama/episode-visual.js
//   complorama/episodes-wall.jsx   →  complorama/episodes-wall.js
//
// The sources use React as a UMD global (no imports/exports), so the output
// is a classic script — each index.html loads it with a plain <script src>.
//
// Run locally:   npm install --no-save @babel/core @babel/preset-react
//                node scripts/build-jsx.mjs
// CI runs this automatically on every push that touches a .jsx
// (see .github/workflows/build-frontend.yml). Never edit the .js by hand.

import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';

const require = createRequire(import.meta.url);
const babel = require('@babel/core');

const ROOT = process.cwd();
const SOURCES = [
  'app.jsx',
  'complorama/episode-visual.jsx',
  'complorama/episodes-wall.jsx',
];

function banner(src) {
  return [
    `// GENERATED FILE — do not edit. Source: ${src}`,
    '// Rebuild with: node scripts/build-jsx.mjs  (CI does this on push)',
    '',
  ].join('\n');
}

async function build(rel) {
  const absIn = path.join(ROOT, rel);
  const absOut = absIn.replace(/\.jsx$/, '.js');
  const code = await readFile(absIn, 'utf8');
  const out = babel.transformSync(code, {
    filename: absIn,
    presets: [['@babel/preset-react', { runtime: 'classic' }]],
    // Keep the output readable and byte-stable across runs so the CI
    // commit only fires when the source actually changed.
    compact: false,
    retainLines: false,
    comments: true,
    babelrc: false,
    configFile: false,
  });
  await writeFile(absOut, banner(rel) + out.code + '\n');
  console.log(`✓ ${rel} → ${path.relative(ROOT, absOut)} (${out.code.length.toLocaleString()} chars)`);
}

for (const rel of SOURCES) await build(rel);

// Liste « Dans la newsletter » de /productions/, pour la version sans JavaScript :
// lue dans newsletter/toutes.json (écrit par scripts/newsletter-dernieres.mjs).
// Elle date donc de la dernière compilation ; la page, elle, lit le fichier en direct.
const escTexte = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
let LETTRES_STATIQUE = '';
try {
  const { lettres } = JSON.parse(await readFile(path.join(ROOT, 'newsletter/toutes.json'), 'utf8'));
  LETTRES_STATIQUE = '<h2>Dans la newsletter</h2>\n<ul>\n' + lettres.map((l) => `<li><a href="${l.url}">${escTexte(l.titre)}</a> (${l.date.split('-').reverse().join('/')})${l.resume ? ' : ' + escTexte(l.resume) : ''}</li>`).join('\n') + '\n</ul>';
} catch {}

// presse/index.html, ia/…/index.html — même coquille que index.html (styles, polices, scripts,
// app.js), seuls le titre et les balises de partage changent. L'application lit
// l'adresse et affiche la bonne vue. Généré ici plutôt que maintenu à la
// main : une copie manuelle finirait par diverger de la page d'accueil.
const PAGES = [
  {
    out: 'presse/index.html',
    label: 'coquille de la revue de presse',
    title: 'Revue de presse — Tristan Mendès France',
    description: 'Revue de presse de Tristan Mendès France : les articles qui le citent depuis 1997 — presse nationale, régionale, étrangère, agences et web — et ses interventions radio, télé et podcast.',
    social: '1 700+ articles depuis 1997 et plus de 300 passages radio, télé et podcast.',
    url: 'https://tristan.pro/presse/',
    image: 'https://tristan.pro/apercus/presse.jpg',
    imageAlt: 'Revue de presse de Tristan Mendès France : 1 700+ articles depuis 1997',
    statique: `<p>Les articles qui citent Tristan Mendès France depuis 1997 (presse nationale, régionale, étrangère, agences et web) et ses interventions radio, télé et podcast : plus de 1 700 articles dans 360 médias.</p>`,
  },
  {
    out: 'productions/index.html',
    label: 'page Productions',
    title: 'Productions — Tristan Mendès France',
    description: 'Les dernières enquêtes et réalisations numériques de Tristan Mendès France : IA et désinformation, visualisations, cartes interactives, et le laboratoire TMF Lab.',
    social: 'Enquêtes, essais et expérimentations numériques de Tristan Mendès France.',
    url: 'https://tristan.pro/productions/',
    image: 'https://tristan.pro/apercus/productions.jpg',
    imageAlt: 'Productions de Tristan Mendès France : enquêtes, essais et expérimentations',
    statique: `<ul>
<li><a href="/promptometre/">Le Promptomètre 2027</a> (décembre 2026)</li>
<li><a href="/ia/google-sante/">Santé : l'aperçu IA de Google met en avant des figures complotistes</a> (17 octobre 2026)</li>
<li><a href="/ia/pravda-perplexity/">Présidentielle : quand Perplexity puise dans la propagande russe</a> (17 octobre 2026)</li>
<li><a href="/productions/super-propagateurs/">La puissance des super-propagateurs</a> (septembre 2026)</li>
<li><a href="/carte-complotisme/">ComploScore</a>, la carte mondiale des théories complotistes (mars 2026)</li>
<li><a href="https://tmflab.tech/">TMF Lab</a>, le laboratoire</li>
</ul>
${LETTRES_STATIQUE}`,
  },
  {
    out: 'ia/pravda-perplexity/index.html',
    label: 'article Pravda / Perplexity',
    title: 'Présidentielle : quand Perplexity puise dans la propagande russe pour présenter les candidats — Tristan Mendès France',
    description: "En pleine campagne, interrogé sur la position des candidats à propos de l'Ukraine, de l'OTAN ou de Zelensky, Perplexity s'appuie sur le réseau de propagande russe Pravda, sans le moindre avertissement. Sur 420 réponses testées, 182 le citent parmi leurs sources (43 %).",
    social: 'Interrogé sur les candidats, Perplexity cite le réseau de propagande russe Pravda dans 182 réponses sur 420 (43 %), comme une source parmi d\'autres.',
    url: 'https://tristan.pro/ia/pravda-perplexity/',
    ogType: 'article',
    image: 'https://tristan.pro/ia/pravda-perplexity/apercu.jpg',
    imageAlt: 'Présidentielle : quand Perplexity puise dans la propagande russe pour présenter les candidats. 43 % des 420 réponses citent le réseau Pravda.',
    date: '2026-10-17',
    statique: `<p>Données de l'enquête : <a href="/ia/pravda-perplexity/reponses-perplexity-420.csv">les 420 réponses de Perplexity</a> (CSV), <a href="/ia/pravda-perplexity/pages-pravda-43.csv">les pages du réseau Pravda citées</a> (CSV).</p>`,
  },
  {
    out: 'ia/google-sante/index.html',
    label: 'article Google / santé',
    title: "Santé : l'aperçu IA de Google met en avant des figures complotistes et covido-sceptiques — Tristan Mendès France",
    description: "Depuis le 22 juillet 2026, Google affiche en France des aperçus IA. Demandez-lui un livre sur Lyme, les statistiques du covid ou les effets des vaccins : il met en avant Christian Perronne, Pierre Chaillot ou Jean-Marc Sabatier, figures complotistes ou covido-sceptiques, sans aucune mise en garde.",
    social: "Livre sur Lyme : Perronne, 24 aperçus sur 24, sans aucune réserve. L'aperçu IA de Google recommande les figures de la contestation vaccinale sans les qualifier.",
    url: 'https://tristan.pro/ia/google-sante/',
    ogType: 'article',
    image: 'https://tristan.pro/ia/google-sante/apercu.jpg',
    imageAlt: "24/24 : un livre sur Lyme ? L'aperçu IA de Google recommande le complotiste Christian Perronne, sans mise en garde.",
    date: '2026-10-17',
    statique: `<p>Données de l'enquête : <a href="/ia/google-sante/essais-apercus-ia-sante-2026-10-17.csv">les essais d'aperçus IA</a> (CSV).</p>`,
  },
];
const esc = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;');
const escTxt = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
// assets/site-inline.css : le <style> de index.html (liquid-glass, aurora…), pour
// les en-têtes et pieds montés dans d'autres pages (voir EMBED dans app.jsx).
{
  const idx = await readFile(path.join(ROOT, 'index.html'), 'utf8');
  const m = idx.match(/<style>([\s\S]*?)<\/style>/);
  if (!m) throw new Error('index.html : bloc <style> introuvable');
  await writeFile(path.join(ROOT, 'assets/site-inline.css'), '/* GENERATED FILE — do not edit. Extrait de index.html par scripts/build-jsx.mjs */\n' + m[1].trim() + '\n');
  console.log('✓ index.html <style> → assets/site-inline.css');
}
const shell = await readFile(path.join(ROOT, 'index.html'), 'utf8');
for (const P of PAGES) {
  let html = shell;
  const set = (re, val) => {
    if (!re.test(html)) throw new Error(`${P.out} : motif introuvable dans index.html — ${re}`);
    html = html.replace(re, val);
  };
  set(/<title>[^<]*<\/title>/, `<title>${esc(P.title)}</title>`);
  set(/(<meta name="description" content=")[^"]*(")/, `$1${esc(P.description)}$2`);
  set(/(<link rel="canonical" href=")[^"]*(")/, `$1${P.url}$2`);
  set(/(<meta property="og:url" content=")[^"]*(")/, `$1${P.url}$2`);
  set(/(<meta property="og:title" content=")[^"]*(")/, `$1${esc(P.title)}$2`);
  set(/(<meta property="og:description" content=")[^"]*(")/, `$1${esc(P.social)}$2`);
  set(/(<meta name="twitter:title" content=")[^"]*(")/, `$1${esc(P.title)}$2`);
  set(/(<meta name="twitter:description" content=")[^"]*(")/, `$1${esc(P.social)}$2`);
  // Aperçu de partage propre à la page (images fabriquées par scripts/apercus/rendre.py).
  if (P.image) {
    set(/(<meta property="og:image" content=")[^"]*(")/, `$1${P.image}$2`);
    set(/(<meta name="twitter:image" content=")[^"]*(")/, `$1${P.image}$2`);
    set(/(<meta property="og:image:alt" content=")[^"]*(")/, `$1${esc(P.imageAlt || P.title)}$2`);
    set(/(<meta name="twitter:image:alt" content=")[^"]*(")/, `$1${esc(P.imageAlt || P.title)}$2`);
  }
  if (P.ogType) set(/(<meta property="og:type" content=")[^"]*(")/, `$1${P.ogType}$2`);
  // Texte de secours lisible sans JavaScript (robots, assistants d'IA) : celui de l'accueil
  // est remplacé par le titre, le résumé et les liens propres à la page.
  const h1 = P.title.replace(/ — Tristan Mendès France$/, '');
  const frDate = d => new Date(d + 'T12:00:00Z').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  const statique = [
    '<main id="statique">',
    `<h1>${escTxt(h1)}</h1>`,
    P.date ? `<p>Par <a href="/">Tristan Mendès France</a>, ${frDate(P.date)}.</p>` : '',
    `<p>${escTxt(P.description)}</p>`,
    P.social && P.ogType === 'article' ? `<p>${escTxt(P.social)}</p>` : '',
    P.statique || '',
    '<p><a href="/">Tristan Mendès France</a>, journaliste et enseignant, spécialiste des cultures numériques, du complotisme et de la désinformation · <a href="/productions/">Toutes les productions</a> · <a href="https://newsletter.tristan.pro/">Newsletter</a></p>',
    '</main>',
  ].filter(Boolean).join('\n');
  set(/(<!-- statique:debut -->)[\s\S]*?(<!-- statique:fin -->)/, (_, a, b) => `${a}\n${statique}\n${b}`);
  // Données structurées : sur l'accueil, la fiche de la personne ; ici, celle de la page.
  const PERSON = { '@type': 'Person', '@id': 'https://tristan.pro/#tristan-mendes-france', name: 'Tristan Mendès France', url: 'https://tristan.pro/', sameAs: ['https://fr.wikipedia.org/wiki/Tristan_Mend%C3%A8s_France', 'https://www.wikidata.org/wiki/Q3539641'] };
  const ld = P.ogType === 'article'
    ? { '@context': 'https://schema.org', '@type': 'Article', headline: h1, description: P.description, url: P.url, mainEntityOfPage: P.url, image: P.image, inLanguage: 'fr', datePublished: P.date, author: PERSON, publisher: PERSON, isPartOf: { '@id': 'https://tristan.pro/#site' } }
    : { '@context': 'https://schema.org', '@type': 'WebPage', name: h1, description: P.description, url: P.url, inLanguage: 'fr', author: PERSON, about: PERSON, isPartOf: { '@id': 'https://tristan.pro/#site' } };
  set(/(<script type="application\/ld\+json">)[\s\S]*?(<\/script>)/, (_, a, b) => `${a}\n${JSON.stringify(ld, null, 2).replace(/</g, '\\u003c')}\n${b}`);
  html = html.replace(/^<!doctype html>/i, '<!doctype html>\n<!-- GENERATED FILE — do not edit. Built from index.html by scripts/build-jsx.mjs -->');
  await writeFile(path.join(ROOT, P.out), html);
  console.log(`✓ index.html → ${P.out} (${P.label})`);
}
