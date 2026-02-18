from src.domain.repositories import TodoRepository
from src.infrastructure.repositories import InMemoryTodoRepository
from src.application.use_cases import (
    CreateTodoUseCase,
    GetTodoUseCase,
    ListTodosUseCase,
    CompleteTodoUseCase,
    DeleteTodoUseCase,
)


_todo_repository: TodoRepository = InMemoryTodoRepository()


def get_todo_repository() -> TodoRepository:
    """
    🔌 INJECTION DE DÉPENDANCE
    
    Cette fonction fournit le repository à utiliser.
    
    POURQUOI CETTE FONCTION ?
    
    1. POINT CENTRAL : Un seul endroit pour changer l'implémentation
    2. SINGLETON : On utilise la même instance partout (pour InMemory)
    3. FLEXIBILITÉ : Facile de changer pour une vraie DB
    
    COMMENT CHANGER POUR POSTGRES ?
    
    # Créez d'abord PostgresTodoRepository qui implémente TodoRepository
    
    def get_todo_repository() -> TodoRepository:
        db_session = get_database_session()
        return PostgresTodoRepository(db_session)
    
    Et voilà ! Tout le reste fonctionne sans changement !
    """
    return _todo_repository


def get_create_todo_use_case() -> CreateTodoUseCase:
    """
    Fournit le Use Case pour créer une tâche
    
    INJECTION : On injecte le repository dans le Use Case
    """
    return CreateTodoUseCase(get_todo_repository())


def get_get_todo_use_case() -> GetTodoUseCase:
    """
    Fournit le Use Case pour récupérer une tâche
    """
    return GetTodoUseCase(get_todo_repository())


def get_list_todos_use_case() -> ListTodosUseCase:
    """
    Fournit le Use Case pour lister les tâches
    """
    return ListTodosUseCase(get_todo_repository())


def get_complete_todo_use_case() -> CompleteTodoUseCase:
    """
    Fournit le Use Case pour compléter une tâche
    """
    return CompleteTodoUseCase(get_todo_repository())


def get_delete_todo_use_case() -> DeleteTodoUseCase:
    """
    Fournit le Use Case pour supprimer une tâche
    """
    return DeleteTodoUseCase(get_todo_repository())
