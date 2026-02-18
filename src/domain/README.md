# 🎯 DOMAIN LAYER - Couche 1 (Cœur du Système)

## 📖 Qu'est-ce que le Domain ?

Le **Domain** est le **cœur de votre application**. C'est la couche la plus importante car elle contient :
- Les **règles métier fondamentales** de votre entreprise
- Les **entités** qui représentent vos concepts métier
- Les **interfaces** (contrats) que les autres couches doivent implémenter

## 🎯 Règle d'Or

**Cette couche ne dépend de RIEN !**

- ❌ Pas de FastAPI
- ❌ Pas de SQLAlchemy
- ❌ Pas de Pydantic
- ❌ Pas de bibliothèques externes
- ✅ Seulement du Python pur

## 📁 Structure

```
domain/
├── entities/           # Les objets métier
│   └── todo.py        # Entité Todo
└── repositories/      # Les interfaces (contrats)
    └── todo_repository.py  # Interface TodoRepository
```

## 🏗️ Composants

### 1. Entities (Entités)

**Fichier** : `entities/todo.py`

**Rôle** : Représente un concept métier (ici, une Tâche)

**Caractéristiques** :
```python
class Todo:
    def __init__(self, title: str, description: str = None):
        self.title = title
        self.description = description
        self.completed = False
        self._validate()  # ← Validation des règles métier
    
    def mark_as_completed(self):
        """Règle métier : comment compléter une tâche"""
        self.completed = True
        self.updated_at = datetime.now()
```

**Pourquoi c'est important ?**
- L'entité **encapsule les règles métier**
- Elle garantit que les données sont toujours valides
- Elle peut être testée sans base de données ni API

### 2. Repositories (Interfaces)

**Fichier** : `repositories/todo_repository.py`

**Rôle** : Définit un **contrat** pour la persistance des données

**Caractéristiques** :
```python
class TodoRepository(ABC):
    @abstractmethod
    def save(self, todo: Todo) -> Todo:
        """Sauvegarde une tâche"""
        pass
    
    @abstractmethod
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        """Trouve une tâche par ID"""
        pass
```

**Pourquoi une interface ?**

1. **Inversion de dépendance** : Le Domain dit "j'ai besoin de sauvegarder", l'Infrastructure dit "je sais comment"
2. **Flexibilité** : Plusieurs implémentations possibles (InMemory, Postgres, MongoDB)
3. **Testabilité** : On peut créer des fakes pour les tests

## 💡 Exemple Concret

### Scénario : Créer une tâche

**❌ MAUVAISE APPROCHE (sans Clean Architecture)**
```python
# Tout mélangé dans un seul fichier
@app.post("/todos")
def create_todo(title: str):
    # Validation ici
    if not title:
        raise ValueError("Titre vide")
    
    # Logique métier ici
    todo = {"title": title, "completed": False}
    
    # Accès DB ici
    db.execute("INSERT INTO todos ...")
    
    return todo
```

**✅ BONNE APPROCHE (avec Clean Architecture)**
```python
# Domain : Entité avec règles métier
class Todo:
    def __init__(self, title: str):
        if not title:
            raise ValueError("Titre vide")  # ← Règle métier
        self.title = title
        self.completed = False

# Domain : Interface
class TodoRepository(ABC):
    @abstractmethod
    def save(self, todo: Todo) -> Todo:
        pass

# Use Case : Logique applicative
class CreateTodoUseCase:
    def __init__(self, repository: TodoRepository):
        self.repository = repository
    
    def execute(self, title: str) -> Todo:
        todo = Todo(title)  # ← Utilise l'entité
        return self.repository.save(todo)  # ← Utilise l'interface

# Infrastructure : Implémentation
class PostgresTodoRepository(TodoRepository):
    def save(self, todo: Todo) -> Todo:
        # Code SQL ici
        pass

# API : Point d'entrée
@app.post("/todos")
def create_todo(title: str):
    use_case = CreateTodoUseCase(PostgresTodoRepository())
    return use_case.execute(title)
```

## 🎓 Avantages

### 1. Indépendance Technologique

Vous pouvez changer de framework sans toucher au Domain :
```python
# Aujourd'hui : FastAPI
@app.post("/todos")
def create_todo(...):
    use_case.execute(...)

# Demain : Flask
@app.route("/todos", methods=["POST"])
def create_todo(...):
    use_case.execute(...)  # ← Même code !

# Après-demain : CLI
def main():
    use_case.execute(...)  # ← Toujours le même !
```

### 2. Testabilité Maximale

```python
# Test sans base de données ni API
def test_create_todo():
    # Arrange
    fake_repo = FakeTodoRepository()
    use_case = CreateTodoUseCase(fake_repo)
    
    # Act
    todo = use_case.execute("Test")
    
    # Assert
    assert todo.title == "Test"
    assert not todo.completed
```

### 3. Règles Métier Centralisées

Toute la logique métier est dans le Domain :
```python
# Si on veut ajouter une règle : "max 200 caractères"
class Todo:
    def __init__(self, title: str):
        if len(title) > 200:
            raise ValueError("Titre trop long")  # ← Une seule fois !
```

Cette règle sera respectée partout : API, CLI, tests, etc.

## 🚀 Comment Utiliser ?

### Créer une nouvelle entité

1. Créez un fichier dans `entities/`
2. Définissez votre classe avec les règles métier
3. Ajoutez les méthodes qui encapsulent la logique

```python
# entities/user.py
class User:
    def __init__(self, email: str, name: str):
        self.email = email
        self.name = name
        self._validate()
    
    def _validate(self):
        if "@" not in self.email:
            raise ValueError("Email invalide")
```

### Créer une nouvelle interface

1. Créez un fichier dans `repositories/`
2. Définissez une classe abstraite avec `ABC`
3. Déclarez les méthodes avec `@abstractmethod`

```python
# repositories/user_repository.py
from abc import ABC, abstractmethod

class UserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> User:
        pass
    
    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        pass
```

## ⚠️ Ce qu'il NE faut PAS faire

### ❌ Dépendre de frameworks externes
```python
# MAUVAIS
from fastapi import HTTPException  # ← FastAPI dans le Domain !

class Todo:
    def validate(self):
        if not self.title:
            raise HTTPException(...)  # ← NON !
```

### ❌ Accéder à la base de données
```python
# MAUVAIS
class Todo:
    def save(self):
        db.execute("INSERT ...")  # ← NON ! C'est le rôle du Repository
```

### ❌ Gérer les requêtes HTTP
```python
# MAUVAIS
class Todo:
    def to_json(self):
        return {"title": self.title}  # ← NON ! C'est le rôle de Presentation
```

## 📚 Ressources

- [Domain-Driven Design - Eric Evans](https://www.domainlanguage.com/ddd/)
- [Clean Architecture - Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)

---

**🎯 Principe clé** : Le Domain est le **cœur stable** de votre application. Tout le reste peut changer, mais le Domain reste !
