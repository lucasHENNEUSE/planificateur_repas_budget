"""
main.py : le point de départ de l'application Éco-Frigo.
C'est ce fichier qu'on lance. Il démarre le serveur, affiche la page web
et branche les routes de l'API.
"""
import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from data.database import creer_index

# On lit les clés secrètes du fichier .env
# (à faire avant d'importer les routes, qui en ont besoin)
load_dotenv()
from api.api_routes import router


@asynccontextmanager
async def lifespan(app):
    """Au démarrage de l'application, on prépare la base de données."""
    creer_index()
    yield


# On crée l'application
app = FastAPI(
    title="Eco-Frigo API",
    description="API de planification de repas selon un budget",
    version="1.0.0",
    lifespan=lifespan
)

# On ajoute toutes les routes écrites dans api/api_routes.py
app.include_router(router)

# Le dossier où se trouve la page web
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    """Affiche la page web de l'application."""
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    """Le navigateur demande toujours une icône : on répond qu'il n'y en a pas."""
    return Response(status_code=204)


# Lance le serveur quand on écrit « python main.py »
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
