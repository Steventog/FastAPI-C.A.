# 🗄️ INFRASTRUCTURE LAYER - Couche 3 (Interface Adapters)

## 📖 Qu'est-ce que l'Infrastructure Layer ?

L'**Infrastructure Layer** contient les **implémentations concrètes** des interfaces définies dans le Domain.

C'est ici que vous gérez :
- La **persistance des données** (base de données, fichiers, API externes)
- Les **détails techniques** (SQL, NoSQL, cache, etc.)
- Les **adaptateurs** vers le monde extérieur

## 🎯 Rôle

L'Infrastructure **implémente les contrats** définis par le Domain :

```python
# Domain définit le CONTRAT (interface)
class TodoRepository(ABC):
    @abstractmethod
    def save(self, todo: Todo) -> Todo:
        pass

# Infrastructure fournit l'IMPLÉMENTATION
class InMemoryTodoRepository(TodoRepository):
    def save(self, todo: Todo) -> Todo:
        self._todos[todo.id] = todo
        return todo
```

## 📁 Structure

```
infrastructure/
├── repositories/           # Implémentations des repositories
│   └── in_memory_todo_repository.py
└── database/              # Configuration DB (optionnel)
    ├── connection.py
    └── models.py
```

## 🏗️ Implémentations Possibles

### 1. In-Memory Repository (Actuel)

**Fichier** : `repositories/in_memory_todo_repository.py`

**Avantages** :
- ✅ Simple et rapide
- ✅ Parfait pour les tests
- ✅ Pas de dépendances externes
- ✅ Idéal pour prototyper

**Inconvénients** :
- ❌ Données perdues au redémarrage
- ❌ Pas de persistance réelle
- ❌ Pas adapté pour la production

```python
class InMemoryTodoRepository(TodoRepository):
    def __init__(self):
        self._todos: Dict[int, Todo] = {}
        self._next_id: int = 1
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            todo.id = self._next_id
            self._next_id += 1
        self._todos[todo.id] = todo
        return todo
    
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        return self._todos.get(todo_id)
```

### 2. SQLite Repository (Exemple)

**Avantages** :
- ✅ Persistance réelle
- ✅ Pas de serveur DB nécessaire
- ✅ Fichier local simple

```python
import sqlite3
from typing import Optional, List
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository

class SQLiteTodoRepository(TodoRepository):
    def __init__(self, db_path: str = "todos.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN NOT NULL DEFAULT 0,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    
    def save(self, todo: Todo) -> Todo:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if todo.id is None:
            # INSERT
            cursor.execute("""
                INSERT INTO todos (title, description, completed, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (todo.title, todo.description, todo.completed, 
                  todo.created_at, todo.updated_at))
            todo.id = cursor.lastrowid
        else:
            # UPDATE
            cursor.execute("""
                UPDATE todos 
                SET title=?, description=?, completed=?, updated_at=?
                WHERE id=?
            """, (todo.title, todo.description, todo.completed, 
                  todo.updated_at, todo.id))
        
        conn.commit()
        conn.close()
        return todo
    
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, title, description, completed, created_at, updated_at
            FROM todos WHERE id = ?
        """, (todo_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
        
        return Todo(
            id=row[0],
            title=row[1],
            description=row[2],
            completed=bool(row[3]),
            created_at=row[4],
            updated_at=row[5]
        )
    
    def find_all(self) -> List[Todo]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, title, description, completed, created_at, updated_at
            FROM todos
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            Todo(
                id=row[0],
                title=row[1],
                description=row[2],
                completed=bool(row[3]),
                created_at=row[4],
                updated_at=row[5]
            )
            for row in rows
        ]
    
    def delete(self, todo_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    def exists(self, todo_id: int) -> bool:
        return self.find_by_id(todo_id) is not None
```

### 3. PostgreSQL Repository (Exemple avec SQLAlchemy)

**Avantages** :
- ✅ Base de données production-ready
- ✅ Scalable
- ✅ Transactions ACID

```python
from sqlalchemy.orm import Session
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository
from .models import TodoModel  # Modèle SQLAlchemy

class PostgresTodoRepository(TodoRepository):
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            # CREATE
            db_todo = TodoModel(
                title=todo.title,
                description=todo.description,
                completed=todo.completed,
                created_at=todo.created_at,
                updated_at=todo.updated_at
            )
            self.db.add(db_todo)
            self.db.commit()
            self.db.refresh(db_todo)
            todo.id = db_todo.id
        else:
            # UPDATE
            db_todo = self.db.query(TodoModel).filter(
                TodoModel.id == todo.id
            ).first()
            
            if db_todo:
                db_todo.title = todo.title
                db_todo.description = todo.description
                db_todo.completed = todo.completed
                db_todo.updated_at = todo.updated_at
                self.db.commit()
        
        return todo
    
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        db_todo = self.db.query(TodoModel).filter(
            TodoModel.id == todo_id
        ).first()
        
        if db_todo is None:
            return None
        
        return self._to_entity(db_todo)
    
    def find_all(self) -> List[Todo]:
        db_todos = self.db.query(TodoModel).all()
        return [self._to_entity(db_todo) for db_todo in db_todos]
    
    def delete(self, todo_id: int) -> bool:
        db_todo = self.db.query(TodoModel).filter(
            TodoModel.id == todo_id
        ).first()
        
        if db_todo is None:
            return False
        
        self.db.delete(db_todo)
        self.db.commit()
        return True
    
    def exists(self, todo_id: int) -> bool:
        return self.db.query(TodoModel).filter(
            TodoModel.id == todo_id
        ).first() is not None
    
    def _to_entity(self, db_todo: TodoModel) -> Todo:
        """Convertit un modèle SQLAlchemy en entité Domain"""
        return Todo(
            id=db_todo.id,
            title=db_todo.title,
            description=db_todo.description,
            completed=db_todo.completed,
            created_at=db_todo.created_at,
            updated_at=db_todo.updated_at
        )
```

## 🔄 Changer d'Implémentation

**C'est ici que la Clean Architecture brille !** 🌟

Pour changer de base de données, vous ne modifiez qu'**UN SEUL FICHIER** :

```python
# presentation/dependencies/dependencies.py

# AVANT (In-Memory)
def get_todo_repository() -> TodoRepository:
    return InMemoryTodoRepository()

# APRÈS (SQLite)
def get_todo_repository() -> TodoRepository:
    return SQLiteTodoRepository("todos.db")

# OU (PostgreSQL)
def get_todo_repository() -> TodoRepository:
    db_session = get_database_session()
    return PostgresTodoRepository(db_session)
```

**Tout le reste du code reste INCHANGÉ !**
- ✅ Domain : inchangé
- ✅ Use Cases : inchangés
- ✅ API Routes : inchangées

## 🧪 Tester l'Infrastructure

### Test du Repository In-Memory

```python
import pytest
from src.domain.entities import Todo
from src.infrastructure.repositories import InMemoryTodoRepository

def test_save_new_todo():
    # Arrange
    repository = InMemoryTodoRepository()
    todo = Todo(title="Test")
    
    # Act
    saved_todo = repository.save(todo)
    
    # Assert
    assert saved_todo.id == 1
    assert saved_todo.title == "Test"

def test_find_by_id():
    # Arrange
    repository = InMemoryTodoRepository()
    todo = Todo(title="Test")
    saved_todo = repository.save(todo)
    
    # Act
    found_todo = repository.find_by_id(saved_todo.id)
    
    # Assert
    assert found_todo is not None
    assert found_todo.id == saved_todo.id
    assert found_todo.title == "Test"

def test_find_by_id_not_found():
    # Arrange
    repository = InMemoryTodoRepository()
    
    # Act
    found_todo = repository.find_by_id(999)
    
    # Assert
    assert found_todo is None
```

## 💡 Patterns et Bonnes Pratiques

### 1. Mapper Domain ↔ Database

Séparez les modèles Domain des modèles Database :

```python
# Domain Entity (logique métier)
class Todo:
    def __init__(self, title: str):
        self.title = title
        self.completed = False

# Database Model (SQLAlchemy)
class TodoModel(Base):
    __tablename__ = "todos"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    completed = Column(Boolean, default=False)

# Mapper
def to_entity(db_todo: TodoModel) -> Todo:
    return Todo(
        id=db_todo.id,
        title=db_todo.title,
        completed=db_todo.completed
    )

def to_model(todo: Todo) -> TodoModel:
    return TodoModel(
        id=todo.id,
        title=todo.title,
        completed=todo.completed
    )
```

### 2. Gestion des Transactions

```python
class PostgresTodoRepository(TodoRepository):
    def save(self, todo: Todo) -> Todo:
        try:
            # Opérations DB
            self.db.add(db_todo)
            self.db.commit()
            return todo
        except Exception as e:
            self.db.rollback()
            raise
```

### 3. Connection Pooling

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    "postgresql://user:pass@localhost/db",
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 🚀 Ajouter une Nouvelle Implémentation

### Étape 1 : Créer le fichier

```python
# infrastructure/repositories/redis_todo_repository.py
import redis
import json
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository

class RedisTodoRepository(TodoRepository):
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            todo.id = self.redis.incr("todo:next_id")
        
        key = f"todo:{todo.id}"
        value = json.dumps({
            "id": todo.id,
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed
        })
        
        self.redis.set(key, value)
        return todo
    
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        key = f"todo:{todo_id}"
        value = self.redis.get(key)
        
        if value is None:
            return None
        
        data = json.loads(value)
        return Todo(
            id=data["id"],
            title=data["title"],
            description=data["description"],
            completed=data["completed"]
        )
```

### Étape 2 : Configurer l'injection

```python
# presentation/dependencies/dependencies.py
import redis

def get_todo_repository() -> TodoRepository:
    redis_client = redis.Redis(host='localhost', port=6379)
    return RedisTodoRepository(redis_client)
```

## ⚠️ Ce qu'il NE faut PAS faire

### ❌ Logique métier dans le Repository

```python
# MAUVAIS
class TodoRepository:
    def save(self, todo: Todo) -> Todo:
        if len(todo.title) > 200:  # ← Validation métier !
            raise ValueError("Titre trop long")
        # ...
```

La validation doit être dans l'entité Domain, pas ici !

### ❌ Dépendance du Domain vers l'Infrastructure

```python
# MAUVAIS - Dans le Domain
from src.infrastructure.repositories import PostgresTodoRepository

class CreateTodoUseCase:
    def __init__(self):
        self.repository = PostgresTodoRepository()  # ← NON !
```

Le Domain ne doit pas connaître l'Infrastructure !

## 📚 Résumé

| Aspect | Description |
|--------|-------------|
| **Rôle** | Implémenter les interfaces du Domain |
| **Contenu** | Repositories, Database, API clients |
| **Dépendances** | Domain (interfaces) |
| **Flexibilité** | Facile à remplacer |
| **Tests** | Testable indépendamment |

---

**🎯 Principe clé** : L'Infrastructure est **remplaçable**. Changez de DB sans toucher au reste !
