// Generates the profile README's SVG cards (light + dark) into ../assets.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const OUT = new URL('../assets/', import.meta.url);
mkdirSync(OUT, { recursive: true });

const THEMES = {
  light: { card: '#F5F5F7', text: '#1D1D1F', sub: '#6E6E73', faint: '#86868B', link: '#0066CC', line: '#E3E3E8' },
  dark: { card: '#1C1C1E', text: '#F5F5F7', sub: '#A1A1A6', faint: '#86868B', link: '#2997FF', line: '#2C2C2E' },
};
const FONT = `-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif`;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// Logo glyphs: Simple Icons (24px grid) and Devicon for VS Code (128px grid; Simple Icons dropped it).
function icon(file, grid) {
  const src = readFileSync(new URL(file, import.meta.url), 'utf8');
  const inner = src.replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/<title>.*?<\/title>/, '');
  return { inner, grid };
}
const si = (slug) => icon(`./icons/${slug}.svg`, 24);
const ICONS = {
  JavaScript: si('javascript'), TypeScript: si('typescript'), Python: si('python'), Java: si('openjdk'),
  React: si('react'), 'Node.js': si('nodedotjs'), Vite: si('vite'), 'Tailwind CSS': si('tailwindcss'),
  Supabase: si('supabase'), Git: si('git'), GitHub: si('github'), 'VS Code': icon('./icons/vscode.svg', 128),
  Arduino: si('arduino'), ESP32: si('espressif'),
};

const svg = (w, h, label, body) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(label)}">` +
  `<g font-family="${FONT}">${body}</g></svg>\n`;
const text = (x, y, size, weight, fill, s, extra = '') =>
  `<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fill}"${extra}>${esc(s)}</text>`;
const lines = (x, y, size, lh, weight, fill, arr) => arr.map((s, i) => text(x, y + i * lh, size, weight, fill, s)).join('');
const tight = (size) => ` letter-spacing="${(-size * 0.022).toFixed(2)}"`;

function hero(t) {
  return svg(840, 300, 'Benzel Delmo. Building thoughtful software for real-world problems.',
    `<rect width="840" height="300" rx="28" fill="${t.card}"/>` +
    text(56, 78, 17, 600, t.sub, 'Benzel Delmo') +
    text(56, 146, 48, 700, t.text, 'Building thoughtful software', tight(48)) +
    text(56, 204, 48, 700, t.text, 'for real-world problems.', tight(48)) +
    text(56, 252, 17, 400, t.faint, 'BS Information Technology · Batangas State University'));
}

// x0 offsets the card inside its image so two half-width images leave a 16px gutter.
function card(t, { w, h, x0 = 0, eyebrow, title, desc, tags, footer, linked }) {
  const cw = w === 840 ? 840 : 412;
  const x = x0 + 40;
  const descY = 140;
  return svg(w, h, `${title}. ${desc.join(' ')}`,
    `<rect x="${x0}" width="${cw}" height="${h}" rx="28" fill="${t.card}"/>` +
    text(x, 64, 14, 600, t.faint, eyebrow.toUpperCase(), ' letter-spacing="1.2"') +
    text(x, 108, 34, 700, t.text, title, tight(34)) +
    lines(x, descY, 17, 25, 400, t.sub, desc) +
    `<line x1="${x}" y1="${h - 72}" x2="${x0 + cw - 40}" y2="${h - 72}" stroke="${t.line}"/>` +
    text(x, h - 38, 14, 500, t.faint, tags) +
    text(x0 + cw - 40, h - 38, 14, 600, linked ? t.link : t.faint, footer, ' text-anchor="end"'));
}

const GROUPS = [
  ['Languages', ['JavaScript', 'TypeScript', 'Python', 'Java']],
  ['Frontend and backend', ['React', 'Node.js', 'Vite', 'Tailwind CSS']],
  ['Tools and platforms', ['Supabase', 'Git', 'GitHub', 'VS Code']],
  ['Hardware', ['Arduino', 'ESP32']],
];

function stack(t) {
  const cw = 412, ch = 168, gap = 16;
  const body = GROUPS.map(([name, items], i) => {
    const gx = (i % 2) * (cw + gap), gy = Math.floor(i / 2) * (ch + gap);
    const slot = (cw - 48) / 4;
    const logos = items.map((label, j) => {
      const { inner, grid } = ICONS[label];
      const cx = gx + 24 + slot * j + slot / 2;
      const s = 30 / grid;
      return `<g transform="translate(${cx - 15} ${gy + 72}) scale(${s})" fill="${t.text}">${inner}</g>` +
        text(cx, gy + 132, 13, 500, t.sub, label, ' text-anchor="middle"');
    }).join('');
    return `<rect x="${gx}" y="${gy}" width="${cw}" height="${ch}" rx="24" fill="${t.card}"/>` +
      text(gx + 32, gy + 44, 14, 600, t.faint, name.toUpperCase(), ' letter-spacing="1.2"') + logos;
  }).join('');
  return svg(840, ch * 2 + gap, 'Technology stack: JavaScript, TypeScript, Python, Java, React, Node.js, Vite, Tailwind CSS, Supabase, Git, GitHub, VS Code, Arduino, ESP32.', body);
}

const PROJECTS = {
  respondee: { w: 840, h: 260, eyebrow: 'Research platform', title: 'Respondee',
    desc: ['A research participation platform connecting researchers', 'with verified students within their university community.'],
    tags: 'React  ·  FastAPI  ·  Gemini', footer: 'Live demo ↗', linked: true },
  floodcast: { w: 420, h: 340, x0: 0, eyebrow: 'IoT', title: 'Floodcast',
    desc: ['ESP32 sensors collect water-level', 'readings and make flood-monitoring', 'data accessible.'],
    tags: 'ESP32  ·  Arduino  ·  Supabase', footer: 'Private', linked: false },
  dormming: { w: 420, h: 340, x0: 8, eyebrow: 'Expense management', title: 'DormMing',
    desc: ['Helps roommates organize and', 'track shared dorm expenses.'],
    tags: 'Java  ·  Spring Boot  ·  React', footer: 'Repository ↗', linked: true },
};

for (const [mode, t] of Object.entries(THEMES)) {
  writeFileSync(new URL(`hero-${mode}.svg`, OUT), hero(t));
  writeFileSync(new URL(`stack-${mode}.svg`, OUT), stack(t));
  for (const [k, p] of Object.entries(PROJECTS)) writeFileSync(new URL(`${k}-${mode}.svg`, OUT), card(t, p));
}
console.log('ok');
