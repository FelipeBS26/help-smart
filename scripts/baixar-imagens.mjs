#!/usr/bin/env node
/**
 * Baixa para o próprio site as imagens que hoje vêm de fora (Unsplash e ui-avatars)
 * e troca os endereços no index.html, style.css e script.js pelos arquivos locais.
 * Assim, se a imagem sair do Unsplash, ela continua no seu site.
 *
 * Uso (na pasta do site, no terminal do VS Code):
 *   node scripts/baixar-imagens.mjs            → baixa e atualiza os arquivos
 *   node scripts/baixar-imagens.mjs --simular  → só mostra o que faria
 *
 * Requer Node 18 ou mais novo. Não usa nenhuma dependência.
 */
import { mkdir, readFile, writeFile, access } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FILES = ['index.html', 'style.css', 'script.js'];
const OUT_DIR = 'assets/img';
const DRY_RUN = process.argv.includes('--simular');

// Endereços externos de imagem que o script reconhece.
const URL_RE = /https:\/\/(?:images\.unsplash\.com|plus\.unsplash\.com|ui-avatars\.com)\/[^\s"'()<>]+/g;

/** Decide o nome do arquivo local e o endereço de download de cada imagem. */
export function plan(url) {
  const decoded = url.replaceAll('&amp;', '&');
  const u = new URL(decoded);

  if (u.hostname === 'ui-avatars.com') {
    const name = u.searchParams.get('name') ?? 'avatar';
    const slug = name
      .normalize('NFD')
      .replace(/[̀-ͯ]/g, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '');
    u.searchParams.set('size', '128');
    u.searchParams.set('format', 'png');
    return { file: `avatar-${slug}.png`, download: u.toString() };
  }

  // Unsplash: dobra a largura (telas retina), até 1600 px, em WebP.
  const id = u.pathname.split('/').pop() ?? 'imagem';
  const width = Math.min(Number(u.searchParams.get('w') ?? 800) * 2, 1600);
  const dl = new URL(`${u.origin}${u.pathname}`);
  dl.search = new URLSearchParams({ w: String(width), q: '75', fm: 'webp', fit: 'crop', crop: 'entropy' }).toString();
  return { file: `${id}.webp`, download: dl.toString() };
}

async function exists(p) {
  try {
    await access(p);
    return true;
  } catch {
    return false;
  }
}

async function main() {
  const sources = {};
  for (const name of FILES) {
    const full = path.join(ROOT, name);
    if (await exists(full)) sources[name] = await readFile(full, 'utf8');
  }

  const found = new Map(); // url original → { file, download, onde }
  for (const [name, text] of Object.entries(sources)) {
    for (const url of text.match(URL_RE) ?? []) {
      if (!found.has(url)) found.set(url, { ...plan(url), onde: new Set() });
      found.get(url).onde.add(name);
    }
  }

  if (found.size === 0) {
    console.log('Nenhuma imagem externa encontrada. Nada a fazer.');
    return;
  }

  console.log(`${found.size} imagem(ns) externa(s) encontrada(s)${DRY_RUN ? ' (simulação)' : ''}:\n`);
  if (!DRY_RUN) await mkdir(path.join(ROOT, OUT_DIR), { recursive: true });

  const ok = new Map();
  const failed = [];
  for (const [url, info] of found) {
    const local = `${OUT_DIR}/${info.file}`;
    if (DRY_RUN) {
      console.log(`  • ${local}  ←  ${info.download}`);
      continue;
    }
    try {
      const target = path.join(ROOT, local);
      if (!(await exists(target))) {
        const res = await fetch(info.download, { redirect: 'follow' });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const type = res.headers.get('content-type') ?? '';
        if (!type.startsWith('image/')) throw new Error(`resposta não é imagem (${type || 'sem tipo'})`);
        await writeFile(target, Buffer.from(await res.arrayBuffer()));
      }
      ok.set(url, local);
      console.log(`  ✓ ${local}`);
    } catch (err) {
      failed.push({ url, onde: [...info.onde].join(', '), motivo: err instanceof Error ? err.message : String(err) });
      console.log(`  ✗ ${info.file}: ${err instanceof Error ? err.message : err}`);
    }
  }

  if (DRY_RUN) return;

  // Troca os endereços externos pelos arquivos locais.
  for (const [name, text] of Object.entries(sources)) {
    let next = text;
    for (const [url, local] of ok) next = next.replaceAll(url, local);
    if (next !== text) {
      await writeFile(path.join(ROOT, name), next);
      console.log(`\nAtualizado: ${name}`);
    }
  }

  console.log(`\nPronto: ${ok.size} baixada(s), ${failed.length} com problema.`);
  if (failed.length) {
    console.log('\nEstas não existem mais (ou não abriram) e continuam com o endereço externo.');
    console.log('Troque por uma foto sua ou outra imagem, salve em assets/img/ e ajuste o caminho:\n');
    for (const f of failed) console.log(`  • ${f.url}\n    em: ${f.onde} · motivo: ${f.motivo}`);
    process.exitCode = 1;
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => {
    console.error(err);
    process.exitCode = 1;
  });
}
