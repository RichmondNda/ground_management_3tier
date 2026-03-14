## MEDD Frontend (Nuxt 4.4.2)

Frontend Nuxt pour l’application MEDD, basé sur Nuxt 4.4.2, Pinia, ofetch, TailwindCSS et nuxt-auth, conformément à `FRONTEND.md`.

### Démarrage en local

```bash
cd apps/frontend
npm install
npm run dev
```

Assurez-vous que le backend (`core-service`) tourne sur `http://localhost:8000` via `docker-compose.dev.yml`. Le frontend utilisera `http://localhost:8000/api/v1` comme `apiBase` par défaut.

