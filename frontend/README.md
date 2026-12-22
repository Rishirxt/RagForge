# RAGForge frontend

See the repository [README](../README.md) for the full architecture and local setup instructions.

Run the development server with `npm run dev`. By default, the server-side API proxy forwards requests to `http://127.0.0.1:8000`. Set `API_BASE_URL` in the frontend server environment to point at another FastAPI instance.

Available routes: `/`, `/documents`, `/chat`, `/evaluation`, and `/settings`.
