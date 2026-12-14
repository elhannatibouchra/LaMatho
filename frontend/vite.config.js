import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwind from '@tailwindcss/vite';

function publicCache() {
  return {
    name: 'lamatho-public-cache',
    generateBundle(_, bundle) {
      const assets = Object.keys(bundle).filter((name) => name.startsWith('assets/')).sort();
      const version = createHash('sha256').update(assets.join('\n')).digest('hex').slice(0, 12);
      this.emitFile({
        type: 'asset',
        fileName: 'precache.js',
        source: 'self.LAMATHO_CACHE=' + JSON.stringify({
          version, urls: ['/', '/icon.svg', '/manifest.webmanifest', ...assets
            .filter((name) => !name.endsWith('.webp') || name.startsWith('assets/home-panorama-'))
            .map((name) => '/' + name)],
        }),
      });
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwind(), publicCache()],
  server: {
    host: '127.0.0.1',
    strictPort: true,
    fs: { allow: [fileURLToPath(new URL('../', import.meta.url))] },
    proxy: { '/api': 'http://127.0.0.1:' + (process.env.LAMATHO_API_PORT || '8000') },
  },
});
