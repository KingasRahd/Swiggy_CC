# Deployment

## Backend — Render

The repository includes `render.yaml`. Create a new Blueprint in Render from this GitHub repository and set `FRONTEND_ORIGIN` to the Vercel production URL after the frontend has been deployed.

The service serves the API from `Backend` and exposes its health check at `/kitchen`.

## Frontend — Vercel

Import this GitHub repository into Vercel and set the **Root Directory** to `Frontend`.

Set the Vercel environment variable below for Production, Preview, and Development, using the deployed Render URL:

```text
VITE_API_URL=https://your-render-service.onrender.com
```

Redeploy the Vercel project after setting the variable. Then use the deployed Vercel URL as Render's `FRONTEND_ORIGIN` value.
