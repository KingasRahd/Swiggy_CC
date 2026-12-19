# Vercel deployment

Deploy this repository as one Vercel project from the repository root:

- The React/Vite frontend builds from `Frontend`.
- The FastAPI backend is a Vercel Python function served at `/api`.

## One-time Vercel configuration

1. Import the GitHub repository in Vercel with the **Root Directory left as the repository root**.
2. Add a Vercel KV storage integration to the project.
3. Confirm it provides `KV_REST_API_URL` and `KV_REST_API_TOKEN`.
4. Deploy.

Production uses the same deployment origin for the API, via `/api`. No public backend URL or `VITE_API_URL` deployment variable is required.

For local development, `Frontend/.env` points to `http://localhost:8000/api`.
