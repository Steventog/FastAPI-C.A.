from typing import Optional
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository


class CompleteTodoUseCase:
    """
    💼 USE CASE - Marquer une tâche comme complétée
    
    Ce Use Case illustre parfaitement la Clean Architecture :
    
    1. RÉCUPÉRATION : Via le repository (Infrastructure)
    2. LOGIQUE MÉTIER : Via l'entité (Domain)
    3. PERSISTANCE : Via le repository (Infrastructure)
    
    Le Use Case ORCHESTRE, il ne fait pas le travail lui-même !
    """
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    def execute(self, todo_id: int) -> Optional[Todo]:
        """
        Marque une tâche comme complétée
        
        LOGIQUE APPLICATIVE :
        1. Récupérer la tâche
        2. Vérifier qu'elle existe
        3. Appeler la méthode métier mark_as_completed()
        4. Sauvegarder les changements
        5. Retourner la tâche mise à jour
        
        Args:
            todo_id: L'identifiant de la tâche
        
        Returns:
            Optional[Todo]: La tâche complétée, ou None si non trouvée
        """
        todo = self.todo_repository.find_by_id(todo_id)
        
        if todo is None:
            return None
        
        todo.mark_as_completed()
        
        updated_todo = self.todo_repository.save(todo)
        
        return updated_todo
