// Copies the web app into www/ for Capacitor. The web app itself stays a single index.html.
import { cpSync, rmSync, mkdirSync, existsSync } from 'node:fs';
const keep = ['index.html','sw.js','manifest.json','privacy.html','terms.html','apple-touch-icon.png','icon-192.png','icon-512.png','icon-maskable-512.png','foods','exlib','ocr','fb','zx'];
rmSync('www', { recursive: true, force: true }); mkdirSync('www');
for (const f of keep) if (existsSync(f)) cpSync(f, 'www/' + f, { recursive: true });
console.log('www/ ready:', keep.filter(existsSync).length, 'items');
