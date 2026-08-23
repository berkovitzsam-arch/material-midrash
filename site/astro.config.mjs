import { defineConfig } from 'astro/config';

// SITE_URL is the absolute origin (+ subpath) used for canonical/social URLs.
// BASE_PATH must accompany a subpath, e.g. SITE_URL=https://u.github.io/repo BASE_PATH=/repo.
export default defineConfig({
  build: { format: 'directory' },
  site: process.env.SITE_URL || undefined,
  base: process.env.BASE_PATH || undefined,
});
