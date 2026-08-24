// Post-build sitemap generator. Walks dist/**/index.html and emits dist/sitemap.xml.
//
// URL policy mirrors BaseLayout.astro exactly: each page's <link rel="canonical">
// is read from the built HTML and used VERBATIM as the sitemap URL, so sitemap and
// canonical can never drift apart. Pages are expected to carry a canonical whenever
// SITE_URL is set (BaseLayout guarantees this); a page missing one fails the build.
//
// Plain builds (no SITE_URL): BaseLayout omits canonical URLs entirely, so there is
// no absolute URL to put in a sitemap — the script exits gracefully having emitted
// nothing. Documented choice: skip, not empty-with-comment.
//
// Also appends a "Sitemap:" line to dist/robots.txt when one is emitted.
//
// The 404 page (dist/404.html) is deliberately NOT listed: it carries
// <meta name="robots" content="noindex"> and sitemap convention excludes error
// pages. This walk only picks up */index.html, which already skips it — keep it
// that way if the walk ever changes.
import { readdirSync, statSync, readFileSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const siteRoot = fileURLToPath(new URL('..', import.meta.url));
const distDir = join(siteRoot, 'dist');
const SITE_URL = process.env.SITE_URL;
const BASE_PATH = process.env.BASE_PATH || '';

function* walkIndexHtml(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) yield* walkIndexHtml(full);
    else if (entry.isFile() && entry.name === 'index.html') yield full;
  }
}

if (!SITE_URL) {
  console.log('sitemap: SITE_URL not set — skipped (no absolute URLs exist to list).');
} else {
  const origin = new URL(SITE_URL).origin;
  const urls = [];

  for (const file of walkIndexHtml(distDir)) {
    const html = readFileSync(file, 'utf8');

    if (/<meta\s+name="robots"[^>]*noindex/i.test(html)) continue;

    const canonicalMatch = html.match(/<link\s+rel="canonical"\s+href="([^"]+)"/);
    let url;
    if (canonicalMatch) {
      url = canonicalMatch[1];
    } else {
      // Fallback derived with BaseLayout's own normalization: strip any base
      // prefix from the dist-relative path, re-apply exactly one, resolve
      // against the bare origin. A hit here means BaseLayout stopped emitting
      // a canonical somewhere — loud, not silent.
      const relPath = relative(distDir, file).split(sep).join('/');
      const rawPath = `/${relPath.replace(/(^|\/)index\.html$/, '/')}`;
      const bareBase = BASE_PATH.endsWith('/') ? BASE_PATH.slice(0, -1) : BASE_PATH;
      const stripped =
        bareBase && (rawPath === bareBase || rawPath.startsWith(`${bareBase}/`))
          ? rawPath.slice(bareBase.length)
          : rawPath;
      url = new URL(`${bareBase}${stripped}`, origin).href;
      throw new Error(
        `sitemap: ${relPath} has no canonical tag but SITE_URL is set; ` +
          `derived ${url} — fix BaseLayout instead of trusting this fallback.`,
      );
    }
    if (!url.startsWith(origin)) {
      throw new Error(
        `sitemap: canonical ${url} does not resolve against configured origin ${origin}`,
      );
    }
    urls.push({ url, lastmod: statSync(file).mtime });
  }

  urls.sort((a, b) => a.url.localeCompare(b.url));

  const xml =
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    urls
      .map(
        ({ url, lastmod }) =>
          `  <url>\n    <loc>${url}</loc>\n    <lastmod>${lastmod.toISOString().slice(0, 10)}</lastmod>\n  </url>`,
      )
      .join('\n') +
    '\n</urlset>\n';

  writeFileSync(join(distDir, 'sitemap.xml'), xml);

  const robotsPath = join(distDir, 'robots.txt');
  try {
    let robots = readFileSync(robotsPath, 'utf8').replace(/\n*Sitemap: .*\n*/g, '\n').trimEnd();
    const bareBase = BASE_PATH.endsWith('/') ? BASE_PATH.slice(0, -1) : BASE_PATH;
    const sitemapUrl = `${origin}${bareBase}/sitemap.xml`;
    robots += `\nSitemap: ${sitemapUrl}\n`;
    writeFileSync(robotsPath, robots);
  } catch {
    // no robots.txt in build output; nothing to annotate
  }

  console.log(`sitemap: wrote ${urls.length} URLs to dist/sitemap.xml`);
}
