/// <reference types="vite/client" />

/** Declare browser environment variables supplied by Vite. */
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string;
}

/** Add typed environment access to Vite's standard ImportMeta object. */
interface ImportMeta {
  readonly env: ImportMetaEnv;
}

