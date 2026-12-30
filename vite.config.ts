/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  base: '/shriradhakrishna-pratispardha/',
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'auto',
      includeAssets: [
        'assets/icons/shriradhakrishna-pratispardha-logo.svg',
        'assets/icons/shriradhakrishna-pratispardha-icon.svg',
        'assets/icons/apple-touch-icon.png',
        'assets/icons/icon-192.png',
        'assets/icons/icon-512.png',
        'assets/org/shriradhakrishnasharnam-informatics-logo.svg',
      ],
      manifest: {
        name: 'Shriradhakrishna Pratispardha',
        short_name: 'Shriradhakrishna Pratispardha',
        description:
          'Complete offline-first Sanskrit Learning, Shastra-Kavya Library, Reference, Authoring & Competitive Examination Platform in Hindi, English & Classical Sanskrit.',
        start_url: '/shriradhakrishna-pratispardha/',
        scope: '/shriradhakrishna-pratispardha/',
        display: 'standalone',
        orientation: 'any',
        background_color: '#12100E',
        theme_color: '#1B3054',
        lang: 'sa',
        categories: ['education', 'books', 'productivity'],
        icons: [
          {
            src: 'assets/icons/shriradhakrishna-pratispardha-icon.svg',
            sizes: 'any',
            type: 'image/svg+xml',
            purpose: 'any',
          },
          {
            src: 'assets/icons/icon-192.png',
            sizes: '192x192',
            type: 'image/png',
            purpose: 'any',
          },
          {
            src: 'assets/icons/icon-512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any',
          },
          {
            src: 'assets/icons/icon-512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'maskable',
          },
        ],
      },
      workbox: {
        cleanupOutdatedCaches: true,
        globPatterns: ['**/*.{js,css,html,svg,png,woff2}'],
        globIgnores: ['**/shriradhakrishnasharnam-informatics-logo.svg'],
        maximumFileSizeToCacheInBytes: 6 * 1024 * 1024,
        runtimeCaching: [
          {
            urlPattern: ({ url }) =>
              url.pathname.includes('/shriradhakrishna-pratispardha/data/'),
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'shriradhakrishna-pratispardha-data-v3',
              expiration: { maxEntries: 160, maxAgeSeconds: 60 * 60 * 24 * 60 },
            },
          },
          {
            urlPattern: ({ url }) =>
              url.origin === 'https://cdn.jsdelivr.net' &&
              (url.pathname.includes('shriradhakrishna-sanskrit-vangmay') || url.pathname.includes('sanskrit-sahitya')),
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'shriradhakrishna-pratispardha-vangmay-v2',
              expiration: { maxEntries: 180, maxAgeSeconds: 60 * 60 * 24 * 60 },
            },
          },
          {
            urlPattern: ({ url }) =>
              url.origin === 'https://raw.githubusercontent.com' &&
              (url.pathname.includes('shriradhakrishna-sanskrit-vangmay') || url.pathname.includes('sanskrit-sahitya')),
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'shriradhakrishna-pratispardha-vangmay-raw-v2',
              expiration: { maxEntries: 120, maxAgeSeconds: 60 * 60 * 24 * 60 },
            },
          },
          {
            urlPattern: ({ url }) =>
              url.pathname.endsWith('shriradhakrishnasharnam-informatics-logo.svg'),
            handler: 'CacheFirst',
            options: {
              cacheName: 'shriradhakrishna-pratispardha-org-logo-v1',
              expiration: { maxEntries: 4, maxAgeSeconds: 60 * 60 * 24 * 90 },
            },
          },
          {
            urlPattern: ({ url }) =>
              url.origin === 'https://fonts.googleapis.com' ||
              url.origin === 'https://fonts.gstatic.com',
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'shriradhakrishna-pratispardha-fonts-v1',
              expiration: { maxEntries: 20, maxAgeSeconds: 60 * 60 * 24 * 90 },
            },
          },
        ],
      },
    }),
  ],
  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        manualChunks: {
          react: ['react', 'react-dom'],
        },
      },
    },
  },
  worker: {
    format: 'es',
  },
});
