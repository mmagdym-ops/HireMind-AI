export const env = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000",
  apiV1Prefix: import.meta.env.VITE_API_V1_PREFIX ?? "/api/v1",
} as const;

export const apiUrl = (path: string) =>
  `${env.apiBaseUrl}${env.apiV1Prefix}${path}`;
