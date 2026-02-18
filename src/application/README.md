# 💼 APPLICATION LAYER - Couche 2 (Use Cases)

## 📖 Qu'est-ce que l'Application Layer ?

L'**Application Layer** contient les **Use Cases** (cas d'utilisation) de votre application.

Un Use Case représente **une action spécifique** que l'utilisateur peut effectuer :
- Créer une tâche
- Compléter une tâche
- Lister les tâches
- etc.

## 🎯 Rôle

Les Use Cases **orchestrent** la logique métier :
1. Ils utilisent les **entités** du Domain
2. Ils appellent les **repositories** pour la persistance
3. Ils coordonnent les opérations complexes

**Important** : Les Use Cases ne font PAS le travail eux-mêmes, ils **délèguent** !

## 📁 Structure

```
application/
└── use_cases/
    ├── create_todo.py      # Créer une tâche
    ├── get_todo.py         # Récupérer une tâche
    ├── list_todos.py       # Lister les tâches
    ├── complete_todo.py    # Compléter une tâche
    └── delete_todo.py      # Supprimer une tâche
```

## 🏗️ Anatomie d'un Use Case

### Exemple : CreateTodoUseCase

```python
class CreateTodoUseCase:
    """
    Use Case : Créer une nouvelle tâche
    """
    
    def __init__(self, todo_repository: TodoRepository):
        """
        INJECTION DE DÉPENDANCE
        On injecte le repository via le constructeur
        """
        self.todo_repository = todo_repository
    
    def execute(self, title: str, description: str = None) -> Todo:
        """
        ORCHESTRATION
        1. Créer l'entité (validation automatique)
        2. Sauvegarder via le repository
        3. Retourner le résultat
        """
        # Étape 1 : Créer l'entité (Domain)
        todo = Todo(title=title, description=description)
        
        # Étape 2 : Persister (Infrastructure)
        saved_todo = self.todo_repository.save(todo)
        
        # Étape 3 : Retourner
        return saved_todo
```

## 💡 Pourquoi des Use Cases ?

### 1. Séparation des Responsabilités

Chaque couche a son rôle :

```python
# ENTITÉ : Sait CE QU'EST une tâche
class Todo:
    def __init__(self, title: str):
        self.title = title
        self.completed = False

# USE CASE : Sait COMMENT créer une tâche dans le système
class CreateTodoUseCase:
    def execute(self, title: str):
        todo = Todo(title)  # ← Utilise l'entité
        return self.repository.save(todo)  # ← Utilise le repository

# REPOSITORY : Sait OÙ stocker la tâche
class PostgresTodoRepository:
    def save(self, todo: Todo):
        # Code SQL ici
        pass
```

### 2. Logique Métier Centralisée

Toute la logique applicative est dans les Use Cases :

```python
class CreateTodoUseCase:
    def execute(self, title: str):
        # On pourrait ajouter ici :
        # - Vérifier les permissions
        # - Envoyer une notification
        # - Logger l'action
        # - Vérifier un quota (max 100 tâches)
        
        todo = Todo(title)
        return self.repository.save(todo)
```

### 3. Réutilisabilité

Un Use Case peut être appelé depuis n'importe où :

```python
# Depuis une API REST
@app.post("/todos")
def create_todo(request: TodoCreate):
    use_case = CreateTodoUseCase(get_repository())
    return use_case.execute(request.title)

# Depuis une CLI
def main():
    use_case = CreateTodoUseCase(get_repository())
    use_case.execute("Ma tâche")

# Depuis un test
def test_create_todo():
    use_case = CreateTodoUseCase(FakeRepository())
    todo = use_case.execute("Test")
    assert todo.title == "Test"

# Depuis un worker asynchrone
async def process_job(job):
    use_case = CreateTodoUseCase(get_repository())
    use_case.execute(job.title)
```

## 🔄 Flux de Données

Voici comment les données circulent à travers un Use Case :

```
1. 📥 ENTRÉE (paramètres primitifs)
   ↓
2. 🎯 DOMAIN (création d'entités)
   ↓
3. 🗄️ INFRASTRUCTURE (persistance)
   ↓
4. 📤 SORTIE (entités)
```

### Exemple Concret : CompleteTodoUseCase

```python
class CompleteTodoUseCase:
    def __init__(self, repository: TodoRepository):
        self.repository = repository
    
    def execute(self, todo_id: int) -> Optional[Todo]:
        # 1. RÉCUPÉRATION (Infrastructure)
        todo = self.repository.find_by_id(todo_id)
        
        if todo is None:
            return None
        
        # 2. LOGIQUE MÉTIER (Domain)
        todo.mark_as_completed()  # ← L'entité sait comment se compléter
        
        # 3. PERSISTANCE (Infrastructure)
        updated_todo = self.repository.save(todo)
        
        # 4. RETOUR
        return updated_todo
```

**Remarquez** : Le Use Case **orchestre**, il ne fait pas le travail lui-même !

## 🎓 Patterns et Bonnes Pratiques

### 1. Un Use Case = Une Action

Chaque Use Case doit représenter **une seule action métier** :

✅ **BON**
```python
class CreateTodoUseCase:
    def execute(self, title: str) -> Todo:
        pass

class UpdateTodoUseCase:
    def execute(self, todo_id: int, title: str) -> Todo:
        pass
```

❌ **MAUVAIS**
```python
class TodoUseCase:
    def create(self, title: str) -> Todo:
        pass
    
    def update(self, todo_id: int, title: str) -> Todo:
        pass
    
    def delete(self, todo_id: int) -> bool:
        pass
```

### 2. Injection de Dépendances

Toujours injecter les dépendances via le constructeur :

✅ **BON**
```python
class CreateTodoUseCase:
    def __init__(self, repository: TodoRepository):
        self.repository = repository
    
    def execute(self, title: str):
        todo = Todo(title)
        return self.repository.save(todo)
```

❌ **MAUVAIS**
```python
class CreateTodoUseCase:
    def execute(self, title: str):
        repository = PostgresTodoRepository()  # ← Couplage fort !
        todo = Todo(title)
        return repository.save(todo)
```

### 3. Paramètres Primitifs

Les Use Cases acceptent des **types primitifs** en entrée :

✅ **BON**
```python
def execute(self, title: str, description: str) -> Todo:
    pass
```

❌ **MAUVAIS**
```python
from pydantic import BaseModel

def execute(self, request: TodoCreateRequest) -> Todo:  # ← Dépendance Pydantic !
    pass
```

**Pourquoi ?** Pour garder les Use Cases indépendants des frameworks.

### 4. Retourner des Entités

Les Use Cases retournent des **entités du Domain** :

✅ **BON**
```python
def execute(self, title: str) -> Todo:
    return todo  # ← Entité Domain
```

❌ **MAUVAIS**
```python
def execute(self, title: str) -> dict:
    return {"title": todo.title}  # ← Dict !
```

## 🧪 Tester les Use Cases

Les Use Cases sont **très faciles à tester** :

```python
import pytest
from src.domain.entities import Todo
from src.application.use_cases import CreateTodoUseCase

class FakeTodoRepository:
    """Fake repository pour les tests"""
    def __init__(self):
        self.todos = []
    
    def save(self, todo: Todo) -> Todo:
        todo.id = len(self.todos) + 1
        self.todos.append(todo)
        return todo

def test_create_todo_success():
    # Arrange
    repository = FakeTodoRepository()
    use_case = CreateTodoUseCase(repository)
    
    # Act
    todo = use_case.execute("Ma tâche", "Description")
    
    # Assert
    assert todo.id == 1
    assert todo.title == "Ma tâche"
    assert todo.description == "Description"
    assert not todo.completed
    assert len(repository.todos) == 1

def test_create_todo_invalid_title():
    # Arrange
    repository = FakeTodoRepository()
    use_case = CreateTodoUseCase(repository)
    
    # Act & Assert
    with pytest.raises(ValueError):
        use_case.execute("")  # ← Titre vide
```

**Avantages** :
- Pas besoin de base de données
- Pas besoin de serveur HTTP
- Tests rapides et isolés

## 🚀 Ajouter un Nouveau Use Case

### Étape 1 : Créer le fichier

```python
# use_cases/archive_todo.py
from typing import Optional
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository

class ArchiveTodoUseCase:
    """
    Use Case : Archiver une tâche complétée
    """
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    def execute(self, todo_id: int) -> Optional[Todo]:
        """
        Archive une tâche si elle est complétée
        
        Règle métier : On ne peut archiver que les tâches complétées
        """
        # 1. Récupérer la tâche
        todo = self.todo_repository.find_by_id(todo_id)
        
        if todo is None:
            return None
        
        # 2. Vérifier qu'elle est complétée
        if not todo.completed:
            raise ValueError("Impossible d'archiver une tâche non complétée")
        
        # 3. Archiver (on pourrait ajouter un champ archived à l'entité)
        todo.archived = True
        
        # 4. Sauvegarder
        return self.todo_repository.save(todo)
```

### Étape 2 : Exporter dans `__init__.py`

```python
# use_cases/__init__.py
from .archive_todo import ArchiveTodoUseCase

__all__ = [
    # ... autres use cases
    "ArchiveTodoUseCase",
]
```

### Étape 3 : Créer la dépendance

```python
# presentation/dependencies/dependencies.py
def get_archive_todo_use_case() -> ArchiveTodoUseCase:
    return ArchiveTodoUseCase(get_todo_repository())
```

### Étape 4 : Créer la route API

```python
# presentation/api/todo_routes.py
@router.patch("/{todo_id}/archive")
def archive_todo(
    todo_id: int,
    use_case: ArchiveTodoUseCase = Depends(get_archive_todo_use_case)
):
    todo = use_case.execute(todo_id)
    if todo is None:
        raise HTTPException(404)
    return TodoResponse.model_validate(todo)
```

## ⚠️ Ce qu'il NE faut PAS faire

### ❌ Logique métier dans le Use Case

```python
# MAUVAIS
class CompleteTodoUseCase:
    def execute(self, todo_id: int):
        todo = self.repository.find_by_id(todo_id)
        todo.completed = True  # ← Logique métier ici !
        todo.updated_at = datetime.now()  # ← Devrait être dans l'entité
        return self.repository.save(todo)
```

```python
# BON
class CompleteTodoUseCase:
    def execute(self, todo_id: int):
        todo = self.repository.find_by_id(todo_id)
        todo.mark_as_completed()  # ← Délègue à l'entité
        return self.repository.save(todo)
```

### ❌ Dépendre de frameworks

```python
# MAUVAIS
from fastapi import HTTPException

class CreateTodoUseCase:
    def execute(self, title: str):
        if not title:
            raise HTTPException(400, "Titre vide")  # ← FastAPI !
```

### ❌ Accès direct à la base de données

```python
# MAUVAIS
class CreateTodoUseCase:
    def execute(self, title: str):
        db.execute("INSERT INTO todos ...")  # ← NON !
```

## 📚 Résumé

| Aspect | Description |
|--------|-------------|
| **Rôle** | Orchestrer la logique applicative |
| **Dépendances** | Domain uniquement |
| **Entrée** | Types primitifs (str, int, etc.) |
| **Sortie** | Entités du Domain |
| **Testabilité** | Très facile (pas de DB, pas d'API) |
| **Réutilisabilité** | Peut être appelé depuis n'importe où |

---

**🎯 Principe clé** : Les Use Cases **orchestrent**, ils ne font pas le travail eux-mêmes !
