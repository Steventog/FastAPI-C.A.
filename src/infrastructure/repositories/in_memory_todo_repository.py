from typing import List, Optional, Dict
from src.domain.entities import Todo
from src.domain.repositories import TodoRepository


class InMemoryTodoRepository(TodoRepository):
    """
    🗄️ IMPLÉMENTATION CONCRÈTE - Couche 3 (Infrastructure)
    
    Cette classe IMPLÉMENTE l'interface TodoRepository définie dans le Domain.
    Elle stocke les tâches en mémoire (dans un dictionnaire Python).
    
    RÈGLES IMPORTANTES :
    - ✅ Implémente l'interface TodoRepository
    - ✅ Gère la persistance des données (ici en mémoire)
    - ✅ Peut être remplacée par une autre implémentation
    - ❌ Le Domain ne connaît pas cette classe (il connaît l'interface)
    
    POURQUOI EN MÉMOIRE ?
    
    1. SIMPLICITÉ : Pas besoin de base de données pour la démo
    2. TESTS : Parfait pour les tests unitaires (rapide, pas de setup)
    3. PROTOTYPE : Idéal pour prototyper rapidement
    4. DÉMONSTRATION : Montre qu'on peut changer d'implémentation facilement
    
    COMMENT PASSER À UNE VRAIE DB ?
    
    Créez simplement une nouvelle classe :
    
    class PostgresTodoRepository(TodoRepository):
        def __init__(self, db_session):
            self.db = db_session
        
        def save(self, todo: Todo) -> Todo:
            # Code SQLAlchemy ici
            pass
    
    Et changez l'injection de dépendance dans main.py !
    Le reste du code (Domain, Use Cases, API) reste INCHANGÉ !
    
    C'est ça, la puissance de Clean Architecture ! 🚀
    """
    
    def __init__(self):
        """
        Initialise le repository avec un stockage en mémoire
        
        _todos : Dictionnaire {id: Todo}
        _next_id : Compteur pour générer les IDs
        """
        self._todos: Dict[int, Todo] = {}
        self._next_id: int = 1
    
    def save(self, todo: Todo) -> Todo:
        """
        Sauvegarde une tâche (création ou mise à jour)
        
        LOGIQUE :
        - Si todo.id est None → Création (on assigne un nouvel ID)
        - Si todo.id existe → Mise à jour
        
        Args:
            todo: La tâche à sauvegarder
        
        Returns:
            Todo: La tâche sauvegardée avec son ID
        """
        if todo.id is None:
            todo.id = self._next_id
            self._next_id += 1
        
        self._todos[todo.id] = todo
        
        return todo
    
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        """
        Recherche une tâche par son ID
        
        Args:
            todo_id: L'identifiant de la tâche
        
        Returns:
            Optional[Todo]: La tâche si trouvée, None sinon
        """
        return self._todos.get(todo_id)
    
    def find_all(self) -> List[Todo]:
        """
        Récupère toutes les tâches
        
        Returns:
            List[Todo]: Liste de toutes les tâches
        """
        return list(self._todos.values())
    
    def delete(self, todo_id: int) -> bool:
        """
        Supprime une tâche par son ID
        
        Args:
            todo_id: L'identifiant de la tâche à supprimer
        
        Returns:
            bool: True si supprimée, False si non trouvée
        """
        if todo_id in self._todos:
            del self._todos[todo_id]
            return True
        return False
    
    def exists(self, todo_id: int) -> bool:
        """
        Vérifie si une tâche existe
        
        Args:
            todo_id: L'identifiant de la tâche
        
        Returns:
            bool: True si la tâche existe, False sinon
        """
        return todo_id in self._todos
    
    def clear(self) -> None:
        """
        Méthode utilitaire pour vider le repository
        
        Utile pour les tests ou pour réinitialiser l'état
        """
        self._todos.clear()
        self._next_id = 1
