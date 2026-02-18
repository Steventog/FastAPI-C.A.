# 🎓 Guide Complet - Clean Architecture avec FastAPI

## 📚 Table des Matières

1. [Introduction](#introduction)
2. [Démarrage Rapide](#démarrage-rapide)
3. [Comprendre l'Architecture](#comprendre-larchitecture)
4. [Parcours d'Apprentissage](#parcours-dapprentissage)
5. [Exemples Pratiques](#exemples-pratiques)
6. [FAQ](#faq)

---

## Introduction

Ce projet est une **démonstration complète** de Clean Architecture avec FastAPI.

### 🎯 Objectif

Vous apprendre à construire des applications :
- **Maintenables** : Code organisé et facile à comprendre
- **Testables** : Tests unitaires sans base de données
- **Flexibles** : Changez de technologie facilement
- **Scalables** : Architecture qui grandit avec votre projet

### 🏗️ Architecture en 4 Couches

```
┌─────────────────────────────────────────┐
│   4. PRESENTATION (FastAPI)            │  ← API REST
├─────────────────────────────────────────┤
│   3. INFRASTRUCTURE (Repositories)     │  ← Persistance
├─────────────────────────────────────────┤
│   2. APPLICATION (Use Cases)           │  ← Logique métier
├─────────────────────────────────────────┤
│   1. DOMAIN (Entities)                 │  ← Cœur du système
└─────────────────────────────────────────┘
```

**Règle d'Or** : Les dépendances pointent toujours vers l'intérieur !

---

## Démarrage Rapide

### Installation

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application
python main.py
```

### Accès

- **API** : http://localhost:8000
- **Documentation Swagger** : http://localhost:8000/docs
- **Documentation ReDoc** : http://localhost:8000/redoc

### Premier Test

```bash
# Créer une tâche
curl -X POST "http://localhost:8000/todos" \
  -H "Content-Type: application/json" \
  -d '{"title": "Ma première tâche", "description": "Test"}'

# Lister les tâches
curl "http://localhost:8000/todos"
```

---

## Comprendre l'Architecture

### 🎯 Couche 1 : DOMAIN (Cœur)

**Localisation** : `src/domain/`

**Contenu** :
- `entities/todo.py` : L'entité Todo (règles métier)
- `repositories/todo_repository.py` : Interface TodoRepository

**Rôle** : Définit CE QU'EST une tâche et les règles métier

**Exemple** :
```python
class Todo:
    def __init__(self, title: str):
        if not title:
            raise ValueError("Titre vide")  # ← Règle métier
        self.title = title
        self.completed = False
    
    def mark_as_completed(self):
        """Règle métier : comment compléter une tâche"""
        self.completed = True
        self.updated_at = datetime.now()
```

**Caractéristiques** :
- ❌ Aucune dépendance externe
- ✅ Code Python pur
- ✅ Testable sans DB ni API

📖 **Lire** : [src/domain/README.md](src/domain/README.md)

---

### 💼 Couche 2 : APPLICATION (Use Cases)

**Localisation** : `src/application/`

**Contenu** :
- `use_cases/create_todo.py` : Créer une tâche
- `use_cases/complete_todo.py` : Compléter une tâche
- etc.

**Rôle** : Définit COMMENT utiliser les entités

**Exemple** :
```python
class CreateTodoUseCase:
    def __init__(self, repository: TodoRepository):
        self.repository = repository
    
    def execute(self, title: str) -> Todo:
        # 1. Créer l'entité (Domain)
        todo = Todo(title)
        
        # 2. Sauvegarder (Infrastructure)
        return self.repository.save(todo)
```

**Caractéristiques** :
- ✅ Dépend uniquement du Domain
- ✅ Orchestre la logique métier
- ❌ Ne connaît pas FastAPI, SQL, etc.

📖 **Lire** : [src/application/README.md](src/application/README.md)

---

### 🗄️ Couche 3 : INFRASTRUCTURE (Implémentations)

**Localisation** : `src/infrastructure/`

**Contenu** :
- `repositories/in_memory_todo_repository.py` : Stockage en mémoire

**Rôle** : Implémente les interfaces du Domain

**Exemple** :
```python
class InMemoryTodoRepository(TodoRepository):
    def __init__(self):
        self._todos = {}
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            todo.id = self._next_id
            self._next_id += 1
        self._todos[todo.id] = todo
        return todo
```

**Caractéristiques** :
- ✅ Implémente l'interface TodoRepository
- ✅ Gère la persistance
- ✅ Facilement remplaçable (InMemory → Postgres)

📖 **Lire** : [src/infrastructure/README.md](src/infrastructure/README.md)

---

### 🌐 Couche 4 : PRESENTATION (API)

**Localisation** : `src/presentation/`

**Contenu** :
- `api/todo_routes.py` : Routes FastAPI
- `schemas/todo_schemas.py` : Modèles Pydantic
- `dependencies/dependencies.py` : Injection de dépendances

**Rôle** : Expose l'application via HTTP

**Exemple** :
```python
@router.post("/todos", response_model=TodoResponse)
def create_todo(
    data: TodoCreate,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
):
    todo = use_case.execute(data.title, data.description)
    return TodoResponse.model_validate(todo)
```

**Caractéristiques** :
- ✅ Utilise FastAPI
- ✅ Appelle les Use Cases
- ❌ Pas de logique métier

📖 **Lire** : [src/presentation/README.md](src/presentation/README.md)

---

## Parcours d'Apprentissage

### 📖 Niveau 1 : Découverte (30 min)

1. **Lire** le README principal
2. **Lancer** l'application (`python main.py`)
3. **Explorer** la documentation Swagger (http://localhost:8000/docs)
4. **Tester** les endpoints avec curl ou Postman

### 🔍 Niveau 2 : Exploration (1h)

1. **Lire** `src/domain/entities/todo.py`
   - Comprendre l'entité Todo
   - Observer les règles métier

2. **Lire** `src/domain/repositories/todo_repository.py`
   - Comprendre l'interface (contrat)
   - Voir les méthodes abstraites

3. **Lire** `src/application/use_cases/create_todo.py`
   - Comprendre comment le Use Case orchestre
   - Observer l'injection de dépendances

4. **Lire** `src/infrastructure/repositories/in_memory_todo_repository.py`
   - Comprendre l'implémentation concrète
   - Voir comment les données sont stockées

5. **Lire** `src/presentation/api/todo_routes.py`
   - Comprendre les routes FastAPI
   - Observer la conversion Pydantic

### 🛠️ Niveau 3 : Pratique (2h)

#### Exercice 1 : Ajouter un champ "priority"

1. **Domain** : Ajouter `priority` à l'entité Todo
```python
class Todo:
    def __init__(self, title: str, priority: str = "medium"):
        self.priority = priority  # low, medium, high
        self._validate_priority()
    
    def _validate_priority(self):
        if self.priority not in ["low", "medium", "high"]:
            raise ValueError("Priorité invalide")
```

2. **Application** : Mettre à jour CreateTodoUseCase
```python
def execute(self, title: str, description: str = None, priority: str = "medium"):
    todo = Todo(title=title, description=description, priority=priority)
    return self.repository.save(todo)
```

3. **Presentation** : Mettre à jour les schémas
```python
class TodoCreate(BaseModel):
    title: str
    description: Optional[str]
    priority: str = "medium"

class TodoResponse(BaseModel):
    # ... autres champs
    priority: str
```

#### Exercice 2 : Ajouter un filtre "completed"

1. **Domain** : Ajouter une méthode au repository
```python
class TodoRepository(ABC):
    @abstractmethod
    def find_by_completed(self, completed: bool) -> List[Todo]:
        pass
```

2. **Infrastructure** : Implémenter la méthode
```python
class InMemoryTodoRepository(TodoRepository):
    def find_by_completed(self, completed: bool) -> List[Todo]:
        return [t for t in self._todos.values() if t.completed == completed]
```

3. **Application** : Créer un nouveau Use Case
```python
class ListCompletedTodosUseCase:
    def __init__(self, repository: TodoRepository):
        self.repository = repository
    
    def execute(self, completed: bool) -> List[Todo]:
        return self.repository.find_by_completed(completed)
```

4. **Presentation** : Ajouter une route
```python
@router.get("/todos/filter")
def filter_todos(
    completed: bool,
    use_case: ListCompletedTodosUseCase = Depends(...)
):
    todos = use_case.execute(completed)
    return [TodoResponse.model_validate(t) for t in todos]
```

### 🚀 Niveau 4 : Maîtrise (4h+)

#### Projet : Passer à PostgreSQL

1. **Installer SQLAlchemy**
```bash
pip install sqlalchemy psycopg2-binary
```

2. **Créer le modèle SQLAlchemy**
```python
# infrastructure/database/models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class TodoModel(Base):
    __tablename__ = "todos"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000))
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
```

3. **Créer PostgresTodoRepository**
```python
# infrastructure/repositories/postgres_todo_repository.py
class PostgresTodoRepository(TodoRepository):
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def save(self, todo: Todo) -> Todo:
        # Implémentation avec SQLAlchemy
        pass
```

4. **Changer l'injection**
```python
# presentation/dependencies/dependencies.py
def get_todo_repository() -> TodoRepository:
    db_session = get_database_session()
    return PostgresTodoRepository(db_session)
```

**Résultat** : Tout le reste du code reste inchangé ! 🎉

---

## Exemples Pratiques

### Exemple 1 : Créer une Tâche

**Requête HTTP** :
```bash
POST /todos
{
  "title": "Apprendre Clean Architecture",
  "description": "Comprendre les concepts"
}
```

**Flux dans le code** :

1. **Presentation** (`todo_routes.py`)
```python
@router.post("/todos")
def create_todo(data: TodoCreate, use_case: CreateTodoUseCase = Depends(...)):
    todo = use_case.execute(data.title, data.description)
    return TodoResponse.model_validate(todo)
```

2. **Application** (`create_todo.py`)
```python
class CreateTodoUseCase:
    def execute(self, title: str, description: str = None):
        todo = Todo(title=title, description=description)  # ← Domain
        return self.repository.save(todo)  # ← Infrastructure
```

3. **Domain** (`todo.py`)
```python
class Todo:
    def __init__(self, title: str, description: str = None):
        self.title = title
        self.description = description
        self.completed = False
        self._validate()  # ← Règles métier
```

4. **Infrastructure** (`in_memory_todo_repository.py`)
```python
class InMemoryTodoRepository:
    def save(self, todo: Todo) -> Todo:
        todo.id = self._next_id
        self._todos[todo.id] = todo
        return todo
```

**Réponse HTTP** :
```json
{
  "id": 1,
  "title": "Apprendre Clean Architecture",
  "description": "Comprendre les concepts",
  "completed": false,
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Exemple 2 : Compléter une Tâche

**Requête HTTP** :
```bash
PATCH /todos/1/complete
```

**Flux dans le code** :

1. **Presentation** → Appelle `CompleteTodoUseCase`
2. **Use Case** → Récupère la tâche via le repository
3. **Use Case** → Appelle `todo.mark_as_completed()` (Domain)
4. **Use Case** → Sauvegarde via le repository
5. **Presentation** → Retourne la tâche mise à jour

**Code** :
```python
# Use Case
class CompleteTodoUseCase:
    def execute(self, todo_id: int):
        todo = self.repository.find_by_id(todo_id)
        todo.mark_as_completed()  # ← Logique métier dans l'entité
        return self.repository.save(todo)

# Entité
class Todo:
    def mark_as_completed(self):
        self.completed = True
        self.updated_at = datetime.now()
```

---

## FAQ

### ❓ Pourquoi tant de fichiers pour une simple API ?

**Réponse** : Pour les petits projets, c'est effectivement overkill. Mais pour les projets à long terme :
- ✅ Code organisé et facile à maintenir
- ✅ Tests unitaires simples
- ✅ Changements de technologie faciles
- ✅ Équipes peuvent travailler en parallèle

### ❓ Quand utiliser Clean Architecture ?

**Utilisez-la si** :
- Projet à long terme (> 6 mois)
- Équipe de plusieurs développeurs
- Logique métier complexe
- Besoin de changer de technologie

**Ne l'utilisez pas si** :
- Prototype rapide
- Projet personnel simple
- CRUD basique
- Deadline très courte

### ❓ Comment tester sans base de données ?

**Réponse** : Utilisez un Fake Repository !

```python
class FakeTodoRepository(TodoRepository):
    def __init__(self):
        self.todos = []
    
    def save(self, todo: Todo) -> Todo:
        self.todos.append(todo)
        return todo

# Test
def test_create_todo():
    repository = FakeTodoRepository()
    use_case = CreateTodoUseCase(repository)
    
    todo = use_case.execute("Test")
    
    assert len(repository.todos) == 1
    assert repository.todos[0].title == "Test"
```

### ❓ Comment passer de InMemory à Postgres ?

**Réponse** : Changez une seule ligne !

```python
# dependencies.py

# AVANT
def get_todo_repository() -> TodoRepository:
    return InMemoryTodoRepository()

# APRÈS
def get_todo_repository() -> TodoRepository:
    return PostgresTodoRepository(get_db_session())
```

Tout le reste reste inchangé ! 🎉

### ❓ Où mettre la validation ?

**Réponse** : Ça dépend du type de validation !

**Validation métier** → Domain (Entité)
```python
class Todo:
    def __init__(self, title: str):
        if len(title) > 200:
            raise ValueError("Titre trop long")  # ← Règle métier
```

**Validation HTTP** → Presentation (Pydantic)
```python
class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)  # ← Validation HTTP
```

### ❓ Peut-on utiliser Clean Architecture avec Django ?

**Réponse** : Oui ! Clean Architecture est indépendante du framework.

- **Domain** : Reste identique
- **Application** : Reste identique
- **Infrastructure** : Utilisez Django ORM au lieu de SQLAlchemy
- **Presentation** : Utilisez Django Views au lieu de FastAPI

### ❓ Comment gérer les transactions ?

**Réponse** : Dans le Use Case ou le Repository, selon le cas.

**Use Case** (transactions multi-repositories) :
```python
class CreateOrderUseCase:
    def execute(self, order_data):
        with transaction():
            order = self.order_repo.save(order)
            self.inventory_repo.decrease_stock(order.items)
            self.payment_repo.charge(order.total)
```

**Repository** (transactions simples) :
```python
class PostgresRepository:
    def save(self, entity):
        try:
            self.db.add(entity)
            self.db.commit()
        except:
            self.db.rollback()
            raise
```

---

## 📚 Ressources Complémentaires

### 📖 Livres
- **Clean Architecture** - Robert C. Martin
- **Domain-Driven Design** - Eric Evans
- **Implementing Domain-Driven Design** - Vaughn Vernon

### 🌐 Articles
- [The Clean Architecture - Uncle Bob](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [DDD, Hexagonal, Onion, Clean, CQRS](https://herbertograca.com/2017/11/16/explicit-architecture-01-ddd-hexagonal-onion-clean-cqrs-how-i-put-it-all-together/)

### 🎥 Vidéos
- [Clean Architecture - Uncle Bob](https://www.youtube.com/watch?v=2dKZ-dWaCiU)
- [FastAPI Best Practices](https://www.youtube.com/results?search_query=fastapi+clean+architecture)

---

## 🎯 Conclusion

Clean Architecture vous permet de construire des applications :
- **Maintenables** : Code organisé et clair
- **Testables** : Tests unitaires faciles
- **Flexibles** : Changez de technologie sans douleur
- **Scalables** : Architecture qui grandit avec vous

**Principe clé** : Les dépendances pointent toujours vers l'intérieur !

**Prochaines étapes** :
1. ✅ Explorez le code
2. ✅ Faites les exercices
3. ✅ Créez votre propre projet
4. ✅ Partagez vos apprentissages !

Bon apprentissage ! 🚀
