from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class TodoCreate(BaseModel):
    """
    📝 SCHÉMA PYDANTIC - Couche 4 (Presentation)
    
    Ce schéma définit la structure des données pour CRÉER une tâche.
    
    POURQUOI UN SCHÉMA SÉPARÉ ?
    
    1. VALIDATION : Pydantic valide automatiquement les données HTTP
    2. DOCUMENTATION : FastAPI génère la doc Swagger automatiquement
    3. SÉPARATION : L'entité Domain ne dépend pas de Pydantic
    4. FLEXIBILITÉ : On peut avoir des champs différents dans l'API vs le Domain
    
    EXEMPLE :
    - L'API peut accepter "title" et "description"
    - Mais le Domain peut avoir d'autres champs internes
    """
    
    title: str = Field(..., min_length=1, max_length=200, description="Le titre de la tâche")
    description: Optional[str] = Field(None, description="La description optionnelle de la tâche")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Apprendre Clean Architecture",
                "description": "Comprendre les concepts et les appliquer"
            }
        }


class TodoUpdate(BaseModel):
    """
    📝 SCHÉMA PYDANTIC - Pour mettre à jour une tâche
    
    Tous les champs sont optionnels car on peut vouloir
    mettre à jour seulement le titre ou seulement la description.
    """
    
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None


class TodoResponse(BaseModel):
    """
    📤 SCHÉMA PYDANTIC - Pour retourner une tâche
    
    Ce schéma définit comment une tâche est représentée dans les réponses HTTP.
    
    CONVERSION : Domain Entity → API Response
    
    L'entité Todo du Domain est convertie en TodoResponse pour l'API.
    Cela permet de :
    - Contrôler exactement quels champs sont exposés
    - Formater les données pour l'API (ex: dates en ISO format)
    - Cacher des champs internes si nécessaire
    """
    
    id: int = Field(..., description="L'identifiant unique de la tâche")
    title: str = Field(..., description="Le titre de la tâche")
    description: Optional[str] = Field(None, description="La description de la tâche")
    completed: bool = Field(..., description="Indique si la tâche est complétée")
    created_at: datetime = Field(..., description="Date de création")
    updated_at: datetime = Field(..., description="Date de dernière modification")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "Apprendre Clean Architecture",
                "description": "Comprendre les concepts et les appliquer",
                "completed": False,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }
