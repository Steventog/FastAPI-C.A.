from typing import List
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository


class ListTodosUseCase:
    """
    💼 USE CASE - Lister toutes les tâches
    
    Ce Use Case gère la récupération de toutes les tâches.
    
    ÉVOLUTION POSSIBLE :
    
    On pourrait facilement ajouter :
    - Filtrage (seulement les complétées, seulement les actives)
    - Pagination (skip, limit)
    - Tri (par date, par titre)
    - Recherche (par mot-clé)
    
    Tout cela SANS toucher au Domain ni à l'Infrastructure !
    """
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    def execute(self) -> List[Todo]:
        """
        Récupère toutes les tâches
        
        Returns:
            List[Todo]: Liste de toutes les tâches
        """
        return self.todo_repository.find_all()
