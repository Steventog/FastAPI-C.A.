# 🌐 PRESENTATION LAYER - Couche 4 (Frameworks & Drivers)

## 📖 Qu'est-ce que la Presentation Layer ?

La **Presentation Layer** est la couche la plus externe de l'application. C'est le **point d'entrée** qui expose votre application au monde extérieur.

Cette couche contient :
- **API Routes** : Endpoints FastAPI
- **Schemas** : Modèles Pydantic pour validation/sérialisation
- **Dependencies** : Injection de dépendances

## 🎯 Rôle

La Presentation Layer fait le **pont** entre le monde HTTP et votre logique métier :

```
HTTP Request (JSON)
    ↓
Validation (Pydantic)
    ↓
Conversion en types primitifs
    ↓
Appel du Use Case
    ↓
Conversion de l'entité en JSON
    ↓
HTTP Response (JSON)
```

## 📁 Structure

```
presentation/
├── api/                    # Routes FastAPI
│   └── todo_routes.py     # Endpoints /todos
├── schemas/               # Modèles Pydantic
│   └── todo_schemas.py    # TodoCreate, TodoResponse
└── dependencies/          # Injection de dépendances
    └── dependencies.py    # Factories pour Use Cases
```

## 🏗️ Composants

### 1. API Routes

**Fichier** : `api/todo_routes.py`

**Rôle** : Définir les endpoints HTTP

```python
from fastapi import APIRouter, HTTPException, Depends
from src.application.use_cases import CreateTodoUseCase
from src.presentation.schemas import TodoCreate, TodoResponse
from src.presentation.dependencies import get_create_todo_use_case

router = APIRouter(prefix="/todos", tags=["Todos"])

@router.post("", response_model=TodoResponse, status_code=201)
def create_todo(
    todo_data: TodoCreate,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
) -> TodoResponse:
    """
    Crée une nouvelle tâche
    
    FLUX :
    1. FastAPI valide le JSON avec TodoCreate (Pydantic)
    2. FastAPI injecte le Use Case via Depends()
    3. On appelle use_case.execute() avec les données
    4. On convertit l'entité en TodoResponse
    5. FastAPI sérialise en JSON automatiquement
    """
    try:
        todo = use_case.execute(
            title=todo_data.title,
            description=todo_data.description
        )
        return TodoResponse.model_validate(todo)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

**Caractéristiques** :
- ✅ Pas de logique métier (juste du routage)
- ✅ Gestion des erreurs HTTP
- ✅ Validation automatique avec Pydantic
- ✅ Documentation Swagger automatique

### 2. Schemas (Pydantic)

**Fichier** : `schemas/todo_schemas.py`

**Rôle** : Définir la structure des données HTTP

#### TodoCreate (Input)

```python
from pydantic import BaseModel, Field

class TodoCreate(BaseModel):
    """
    Schéma pour créer une tâche
    
    Utilisé pour :
    - Valider les données entrantes
    - Générer la documentation Swagger
    """
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Apprendre Clean Architecture",
                "description": "Comprendre les concepts"
            }
        }
```

#### TodoResponse (Output)

```python
class TodoResponse(BaseModel):
    """
    Schéma pour retourner une tâche
    
    Conversion : Domain Entity → API Response
    """
    id: int
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True  # Permet model_validate(entity)
```

**Pourquoi séparer les schémas ?**

1. **Input vs Output** : Les données entrantes et sortantes peuvent différer
2. **Validation** : Pydantic valide automatiquement
3. **Documentation** : Swagger génère la doc automatiquement
4. **Sécurité** : On contrôle exactement ce qui est exposé

### 3. Dependencies (Injection)

**Fichier** : `dependencies/dependencies.py`

**Rôle** : Fournir les Use Cases et Repositories

```python
from src.domain.repositories import TodoRepository
from src.infrastructure.repositories import InMemoryTodoRepository
from src.application.use_cases import CreateTodoUseCase

# Singleton du repository
_todo_repository: TodoRepository = InMemoryTodoRepository()

def get_todo_repository() -> TodoRepository:
    """
    Fournit le repository à utiliser
    
    POINT CENTRAL pour changer d'implémentation :
    - InMemoryTodoRepository (développement)
    - SQLiteTodoRepository (tests)
    - PostgresTodoRepository (production)
    """
    return _todo_repository

def get_create_todo_use_case() -> CreateTodoUseCase:
    """
    Fournit le Use Case pour créer une tâche
    
    INJECTION : On injecte le repository dans le Use Case
    """
    return CreateTodoUseCase(get_todo_repository())
```

**Avantages** :
- ✅ Un seul endroit pour changer l'implémentation
- ✅ Facilite les tests (on peut injecter des fakes)
- ✅ Respecte le Dependency Inversion Principle

## 🔄 Flux de Données Complet

Voici comment une requête traverse toutes les couches :

```
1. 📥 CLIENT
   POST /todos
   {"title": "Ma tâche", "description": "Description"}

2. 🌐 PRESENTATION (FastAPI)
   - Reçoit la requête HTTP
   - Valide avec TodoCreate (Pydantic)
   - Injecte CreateTodoUseCase (Depends)

3. 💼 APPLICATION (Use Case)
   use_case.execute("Ma tâche", "Description")
   - Crée l'entité Todo
   - Appelle repository.save()

4. 🎯 DOMAIN (Entity)
   Todo("Ma tâche", "Description")
   - Valide les règles métier
   - Crée l'objet avec état initial

5. 🗄️ INFRASTRUCTURE (Repository)
   repository.save(todo)
   - Assigne un ID
   - Stocke en mémoire/DB

6. 🔙 RETOUR
   Infrastructure → Use Case → Presentation
   
7. 📤 CLIENT
   HTTP 201 Created
   {
     "id": 1,
     "title": "Ma tâche",
     "description": "Description",
     "completed": false,
     "created_at": "2024-01-15T10:30:00",
     "updated_at": "2024-01-15T10:30:00"
   }
```

## 🎓 Patterns et Bonnes Pratiques

### 1. Routes Minimalistes

Les routes ne doivent contenir **aucune logique métier** :

✅ **BON**
```python
@router.post("/todos")
def create_todo(
    data: TodoCreate,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
):
    todo = use_case.execute(data.title, data.description)
    return TodoResponse.model_validate(todo)
```

❌ **MAUVAIS**
```python
@router.post("/todos")
def create_todo(data: TodoCreate):
    # Validation ici
    if not data.title:
        raise HTTPException(400, "Titre vide")
    
    # Logique métier ici
    todo = Todo(data.title)
    todo.completed = False
    
    # Accès DB ici
    repository.save(todo)
    
    return todo
```

### 2. Gestion des Erreurs

Convertissez les exceptions métier en erreurs HTTP :

```python
@router.post("/todos")
def create_todo(
    data: TodoCreate,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
):
    try:
        todo = use_case.execute(data.title, data.description)
        return TodoResponse.model_validate(todo)
    
    except ValueError as e:
        # Erreur de validation métier → 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))
    
    except PermissionError as e:
        # Erreur de permission → 403 Forbidden
        raise HTTPException(status_code=403, detail=str(e))
    
    except Exception as e:
        # Erreur inconnue → 500 Internal Server Error
        raise HTTPException(status_code=500, detail="Erreur interne")
```

### 3. Codes de Statut HTTP

Utilisez les bons codes de statut :

```python
# 200 OK - Succès (GET, PATCH)
@router.get("/todos/{id}", status_code=200)

# 201 Created - Ressource créée (POST)
@router.post("/todos", status_code=201)

# 204 No Content - Succès sans corps (DELETE)
@router.delete("/todos/{id}", status_code=204)

# 400 Bad Request - Données invalides
raise HTTPException(status_code=400, detail="...")

# 404 Not Found - Ressource non trouvée
raise HTTPException(status_code=404, detail="...")

# 500 Internal Server Error - Erreur serveur
raise HTTPException(status_code=500, detail="...")
```

### 4. Documentation Swagger

Ajoutez des descriptions pour générer une belle doc :

```python
@router.post(
    "/todos",
    response_model=TodoResponse,
    status_code=201,
    summary="Créer une nouvelle tâche",
    description="Crée une nouvelle tâche avec un titre et une description optionnelle",
    response_description="La tâche créée avec son ID"
)
def create_todo(
    todo_data: TodoCreate,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
) -> TodoResponse:
    """
    Crée une nouvelle tâche.
    
    - **title** : Le titre de la tâche (obligatoire, max 200 caractères)
    - **description** : La description de la tâche (optionnel)
    
    Retourne la tâche créée avec son ID assigné.
    """
    # ...
```

### 5. Validation Pydantic

Utilisez les validateurs Pydantic pour valider les données :

```python
from pydantic import BaseModel, Field, validator

class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    
    @validator('title')
    def title_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Le titre ne peut pas être vide')
        return v.strip()
    
    @validator('description')
    def description_optional(cls, v):
        if v is not None:
            return v.strip()
        return v
```

## 🧪 Tester la Presentation Layer

### Test des Routes (avec TestClient)

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_todo():
    # Arrange
    payload = {
        "title": "Test Todo",
        "description": "Test Description"
    }
    
    # Act
    response = client.post("/todos", json=payload)
    
    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Todo"
    assert data["description"] == "Test Description"
    assert data["completed"] is False
    assert "id" in data

def test_create_todo_invalid():
    # Arrange
    payload = {"title": ""}  # Titre vide
    
    # Act
    response = client.post("/todos", json=payload)
    
    # Assert
    assert response.status_code == 400

def test_get_todo_not_found():
    # Act
    response = client.get("/todos/999")
    
    # Assert
    assert response.status_code == 404
```

### Test des Schemas

```python
from src.presentation.schemas import TodoCreate, TodoResponse
from src.domain.entities import Todo

def test_todo_create_validation():
    # Valid
    schema = TodoCreate(title="Test", description="Desc")
    assert schema.title == "Test"
    
    # Invalid - titre vide
    with pytest.raises(ValueError):
        TodoCreate(title="")

def test_todo_response_from_entity():
    # Arrange
    entity = Todo(id=1, title="Test", description="Desc")
    
    # Act
    response = TodoResponse.model_validate(entity)
    
    # Assert
    assert response.id == 1
    assert response.title == "Test"
    assert response.description == "Desc"
```

## 🚀 Ajouter une Nouvelle Route

### Étape 1 : Créer le schéma (si nécessaire)

```python
# schemas/todo_schemas.py
class TodoUpdate(BaseModel):
    """Schéma pour mettre à jour une tâche"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
```

### Étape 2 : Créer la route

```python
# api/todo_routes.py
@router.patch(
    "/{todo_id}",
    response_model=TodoResponse,
    summary="Mettre à jour une tâche"
)
def update_todo(
    todo_id: int,
    data: TodoUpdate,
    use_case: UpdateTodoUseCase = Depends(get_update_todo_use_case)
) -> TodoResponse:
    """Met à jour une tâche existante"""
    todo = use_case.execute(
        todo_id=todo_id,
        title=data.title,
        description=data.description
    )
    
    if todo is None:
        raise HTTPException(404, f"Tâche {todo_id} non trouvée")
    
    return TodoResponse.model_validate(todo)
```

### Étape 3 : Créer la dépendance

```python
# dependencies/dependencies.py
def get_update_todo_use_case() -> UpdateTodoUseCase:
    return UpdateTodoUseCase(get_todo_repository())
```

## 🌟 Fonctionnalités FastAPI

### 1. Documentation Automatique

FastAPI génère automatiquement :
- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

### 2. Validation Automatique

Pydantic valide automatiquement les données :
```python
# Si le client envoie {"title": ""}, FastAPI retourne automatiquement :
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "ensure this value has at least 1 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

### 3. Sérialisation Automatique

FastAPI sérialise automatiquement en JSON :
```python
@router.get("/todos/{id}")
def get_todo(...) -> TodoResponse:
    return TodoResponse.model_validate(todo)  # ← Converti en JSON automatiquement
```

### 4. Injection de Dépendances

FastAPI injecte automatiquement les dépendances :
```python
@router.post("/todos")
def create_todo(
    data: TodoCreate,  # ← Injecté depuis le body
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)  # ← Injecté
):
    pass
```

## ⚠️ Ce qu'il NE faut PAS faire

### ❌ Logique métier dans les routes

```python
# MAUVAIS
@router.post("/todos")
def create_todo(data: TodoCreate):
    if len(data.title) > 200:  # ← Validation métier !
        raise HTTPException(400)
    
    todo = Todo(data.title)
    todo.completed = False  # ← Logique métier !
    repository.save(todo)
```

### ❌ Accès direct au repository

```python
# MAUVAIS
@router.post("/todos")
def create_todo(data: TodoCreate):
    repository = InMemoryTodoRepository()  # ← Direct !
    todo = Todo(data.title)
    repository.save(todo)
```

Utilisez toujours les Use Cases !

### ❌ Retourner des entités directement

```python
# MAUVAIS
@router.get("/todos/{id}")
def get_todo(...) -> Todo:  # ← Entité Domain !
    return use_case.execute(todo_id)
```

Convertissez toujours en schéma Pydantic :
```python
# BON
@router.get("/todos/{id}")
def get_todo(...) -> TodoResponse:  # ← Schéma Pydantic
    todo = use_case.execute(todo_id)
    return TodoResponse.model_validate(todo)
```

## 📚 Résumé

| Aspect | Description |
|--------|-------------|
| **Rôle** | Point d'entrée HTTP de l'application |
| **Contenu** | Routes, Schemas, Dependencies |
| **Responsabilité** | Routage, validation, sérialisation |
| **Logique métier** | Aucune (délègue aux Use Cases) |
| **Framework** | FastAPI |

---

**🎯 Principe clé** : La Presentation est un **adaptateur** entre HTTP et votre logique métier. Elle ne contient pas de logique !
