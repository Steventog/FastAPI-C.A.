from datetime import datetime
from typing import Optional


class Todo:
    """
    🎯 ENTITÉ DOMAINE - Couche 1 (Cœur métier)
    
    Cette classe représente une TÂCHE dans notre système.
    
    RÈGLES IMPORTANTES :
    - ❌ Aucune dépendance externe (pas de FastAPI, pas de SQLAlchemy)
    - ✅ Code Python pur
    - ✅ Contient les règles métier fondamentales
    - ✅ Peut être testée sans base de données ni framework
    
    POURQUOI ?
    - Cette classe définit CE QU'EST une tâche, indépendamment de :
      * Comment elle est stockée (SQL, NoSQL, fichier)
      * Comment elle est affichée (JSON, HTML, CLI)
      * Quel framework est utilisé (FastAPI, Django, Flask)
    """
    
    def __init__(
        self,
        title: str,
        description: Optional[str] = None,
        id: Optional[int] = None,
        completed: bool = False,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.title = title
        self.description = description
        self.completed = completed
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
        
        self._validate()
    
    def _validate(self) -> None:
        """
        RÈGLE MÉTIER : Validation des données
        
        Une tâche doit avoir un titre non vide.
        C'est une règle métier fondamentale qui ne change jamais,
        peu importe la technologie utilisée.
        """
        if not self.title or not self.title.strip():
            raise ValueError("Le titre de la tâche ne peut pas être vide")
        
        if len(self.title) > 200:
            raise ValueError("Le titre ne peut pas dépasser 200 caractères")
    
    def mark_as_completed(self) -> None:
        """
        RÈGLE MÉTIER : Marquer une tâche comme complétée
        
        Cette méthode encapsule la logique de complétion d'une tâche.
        Elle met à jour l'état ET la date de modification.
        """
        self.completed = True
        self.updated_at = datetime.now()
    
    def mark_as_incomplete(self) -> None:
        """
        RÈGLE MÉTIER : Marquer une tâche comme non complétée
        """
        self.completed = False
        self.updated_at = datetime.now()
    
    def update_content(self, title: Optional[str] = None, description: Optional[str] = None) -> None:
        """
        RÈGLE MÉTIER : Mettre à jour le contenu d'une tâche
        
        Cette méthode garantit que :
        1. Les validations sont respectées
        2. La date de modification est mise à jour
        """
        if title is not None:
            self.title = title
            self._validate()
        
        if description is not None:
            self.description = description
        
        self.updated_at = datetime.now()
    
    def __repr__(self) -> str:
        status = "✅" if self.completed else "⏳"
        return f"<Todo {self.id}: {status} {self.title}>"
    
    def __eq__(self, other) -> bool:
        """
        Deux tâches sont égales si elles ont le même ID
        """
        if not isinstance(other, Todo):
            return False
        return self.id == other.id if self.id and other.id else False
