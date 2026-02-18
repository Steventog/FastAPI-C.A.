"""
🚀 POINT D'ENTRÉE DE L'APPLICATION

Ce fichier est le point de départ de l'application FastAPI.

RESPONSABILITÉS :
1. Créer l'application FastAPI
2. Configurer les routes
3. Configurer les middlewares (CORS, etc.)
4. Lancer le serveur

CLEAN ARCHITECTURE :
Ce fichier fait partie de la couche la plus externe (Frameworks & Drivers).
Il assemble toutes les pièces ensemble, mais ne contient pas de logique métier.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from src.presentation.api import todo_router


def create_app() -> FastAPI:
    """
    Factory pour créer l'application FastAPI
    
    POURQUOI UNE FACTORY ?
    - Facilite les tests (on peut créer plusieurs instances)
    - Permet de configurer différemment selon l'environnement
    - Pattern recommandé pour les applications FastAPI
    """
    app = FastAPI(
        title="Todo API - Clean Architecture Demo",
        description="""
        🏗️ **API de gestion de tâches avec Clean Architecture**
        
        Cette API démontre l'implémentation de Clean Architecture avec FastAPI.
        
        ## Architecture
        
        - **Domain** : Entités et interfaces (Todo, TodoRepository)
        - **Application** : Use Cases (logique métier)
        - **Infrastructure** : Implémentations (InMemoryTodoRepository)
        - **Presentation** : API REST (FastAPI routes)
        
        ## Fonctionnalités
        
        - ✅ Créer une tâche
        - ✅ Lister toutes les tâches
        - ✅ Récupérer une tâche par ID
        - ✅ Marquer une tâche comme complétée
        - ✅ Supprimer une tâche
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    app.include_router(todo_router)
    
    @app.get("/", tags=["Root"])
    def root():
        """
        Route racine - Point d'entrée de l'API
        """
        return {
            "message": "🏗️ Bienvenue sur l'API Todo avec Clean Architecture !",
            "documentation": "/docs",
            "version": "1.0.0",
            "architecture": {
                "pattern": "Clean Architecture",
                "layers": [
                    "1. Domain (Entities + Repositories interfaces)",
                    "2. Application (Use Cases)",
                    "3. Infrastructure (Repository implementations)",
                    "4. Presentation (FastAPI routes)"
                ]
            }
        }
    
    @app.get("/health", tags=["Health"])
    def health_check():
        """
        Health check endpoint
        """
        return {"status": "healthy", "service": "todo-api"}
    
    return app


app = create_app()


if __name__ == "__main__":
    """
    Lance le serveur de développement
    
    COMMANDE : python main.py
    
    Le serveur sera accessible sur :
    - API : http://localhost:8000
    - Documentation Swagger : http://localhost:8000/docs
    - Documentation ReDoc : http://localhost:8000/redoc
    """
    print("🚀 Démarrage de l'API Todo avec Clean Architecture...")
    print("📚 Documentation : http://localhost:8000/docs")
    print("🏥 Health check : http://localhost:8000/health")
    print("")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
