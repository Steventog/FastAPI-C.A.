from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities import Todo


class TodoRepository(ABC):
    """
    🔌 INTERFACE REPOSITORY - Couche 1 (Domain)
    
    Ceci est un CONTRAT (interface) qui définit QUOI faire, pas COMMENT.
    
    RÈGLES IMPORTANTES :
    - ✅ Définit les opérations possibles sur les Todos
    - ❌ Ne contient AUCUNE implémentation concrète
    - ✅ Permet l'inversion de dépendance (Dependency Inversion Principle)
    
    POURQUOI UNE INTERFACE ?
    
    1. INDÉPENDANCE : Le Domain ne dépend pas de l'infrastructure
       - Le Domain dit "j'ai besoin de sauvegarder un Todo"
       - L'Infrastructure dit "je sais comment le faire"
    
    2. FLEXIBILITÉ : Plusieurs implémentations possibles
       - InMemoryTodoRepository (pour les tests)
       - PostgresTodoRepository (pour la production)
       - MongoTodoRepository (si on change de DB)
       - FileTodoRepository (stockage fichier)
    
    3. TESTABILITÉ : On peut créer des "fakes" facilement
       - Pas besoin de vraie DB pour tester les Use Cases
       - Tests rapides et isolés
    
    EXEMPLE D'UTILISATION :
    
    # Dans un Use Case, on utilise l'interface :
    class CreateTodoUseCase:
        def __init__(self, repository: TodoRepository):  # ← Interface !
            self.repository = repository
        
        def execute(self, title: str):
            todo = Todo(title=title)
            return self.repository.save(todo)  # ← On ne sait pas COMMENT c'est sauvegardé
    
    # Au runtime, on injecte l'implémentation concrète :
    repository = PostgresTodoRepository()  # ou InMemoryTodoRepository()
    use_case = CreateTodoUseCase(repository)
    """
    
    @abstractmethod
    def save(self, todo: Todo) -> Todo:
        """
        Sauvegarde une tâche (création ou mise à jour)
        
        Args:
            todo: L'entité Todo à sauvegarder
        
        Returns:
            Todo: La tâche sauvegardée avec son ID
        """
        pass
    
    @abstractmethod
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        """
        Recherche une tâche par son ID
        
        Args:
            todo_id: L'identifiant de la tâche
        
        Returns:
            Optional[Todo]: La tâche si trouvée, None sinon
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[Todo]:
        """
        Récupère toutes les tâches
        
        Returns:
            List[Todo]: Liste de toutes les tâches
        """
        pass
    
    @abstractmethod
    def delete(self, todo_id: int) -> bool:
        """
        Supprime une tâche par son ID
        
        Args:
            todo_id: L'identifiant de la tâche à supprimer
        
        Returns:
            bool: True si supprimée, False si non trouvée
        """
        pass
    
    @abstractmethod
    def exists(self, todo_id: int) -> bool:
        """
        Vérifie si une tâche existe
        
        Args:
            todo_id: L'identifiant de la tâche
        
        Returns:
            bool: True si la tâche existe, False sinon
        """
        pass
