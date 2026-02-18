from src.domain.repositories import TodoRepository


class DeleteTodoUseCase:
    """
    💼 USE CASE - Supprimer une tâche
    
    Ce Use Case gère la suppression d'une tâche.
    
    LOGIQUE SIMPLE MAIS EXTENSIBLE :
    
    Actuellement, c'est juste un appel au repository.
    Mais on pourrait ajouter :
    - Vérification des permissions (l'utilisateur peut-il supprimer ?)
    - Soft delete (marquer comme supprimé au lieu de vraiment supprimer)
    - Logs d'audit
    - Notifications
    
    Tout cela sans toucher au Domain ni à l'API !
    """
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    def execute(self, todo_id: int) -> bool:
        """
        Supprime une tâche par son ID
        
        Args:
            todo_id: L'identifiant de la tâche à supprimer
        
        Returns:
            bool: True si supprimée, False si non trouvée
        """
        return self.todo_repository.delete(todo_id)
