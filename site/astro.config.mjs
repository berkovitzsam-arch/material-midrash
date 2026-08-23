import { defineConfig } from 'astro/config';

export default defineConfig({
  build: { format: 'directory' },
  site: process.env.SITE_URL || undefined,
});
