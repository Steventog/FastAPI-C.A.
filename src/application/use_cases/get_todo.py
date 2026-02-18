from typing import Optional
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository


class GetTodoUseCase:
    """
    💼 USE CASE - Récupérer une tâche par son ID
    
    Ce Use Case gère la logique de récupération d'une tâche.
    
    POURQUOI CE USE CASE ?
    
    Même si c'est simple (juste appeler le repository), avoir un Use Case permet :
    1. Point d'entrée uniforme pour toute l'application
    2. Endroit pour ajouter de la logique (ex: logs, analytics, permissions)
    3. Facilite les tests et le mocking
    4. Respecte le pattern (cohérence architecturale)
    """
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    def execute(self, todo_id: int) -> Optional[Todo]:
        """
        Récupère une tâche par son ID
        
        Args:
            todo_id: L'identifiant de la tâche
        
        Returns:
            Optional[Todo]: La tâche si trouvée, None sinon
        """
        return self.todo_repository.find_by_id(todo_id)
