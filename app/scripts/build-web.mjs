// Copies the game into app/www for the native shell.
// The app build sets window.KD_APP=true, which hides browser-only extras
// (fullscreen button, "Add to Home Screen" tip). The game file itself stays one shared file.
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..', '..');
const www = join(here, '..', 'www');

rmSync(www, { recursive: true, force: true });
mkdirSync(www, { recursive: true });

let html = readFileSync(join(root, 'game.html'), 'utf8');
const flag = '<script>window.KD_APP=true</script>';
if (!html.includes('<head>')) throw new Error('game.html has no <head>');
html = html.replace('<head>', '<head>\n' + flag);
writeFileSync(join(www, 'index.html'), html);
cpSync(join(root, 'img'), join(www, 'img'), { recursive: true });
cpSync(join(root, 'fonts'), join(www, 'fonts'), { recursive: true });
// optional sound files (ASSETS.sound in game.html); the game falls back to generated sounds without them
if (existsSync(join(root, 'snd'))) cpSync(join(root, 'snd'), join(www, 'snd'), { recursive: true });
console.log('www ready:', www);
