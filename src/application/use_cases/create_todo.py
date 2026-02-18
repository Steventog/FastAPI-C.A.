from src.domain.entities import Todo
from src.domain.repositories import TodoRepository


class CreateTodoUseCase:
    """
    💼 USE CASE - Couche 2 (Logique applicative)
    
    Ce Use Case orchestre la création d'une tâche.
    
    RÈGLES IMPORTANTES :
    - ✅ Dépend uniquement du Domain (entities + repositories)
    - ❌ Ne connaît pas FastAPI, SQLAlchemy, ou toute technologie
    - ✅ Contient la logique applicative spécifique
    - ✅ Peut être testé sans framework ni base de données
    
    POURQUOI UN USE CASE ?
    
    1. SÉPARATION DES RESPONSABILITÉS
       - L'entité Todo sait CE QU'EST une tâche
       - Le Use Case sait COMMENT créer une tâche dans le système
       - Le Repository sait OÙ stocker la tâche
    
    2. LOGIQUE MÉTIER CENTRALISÉE
       - Toute la logique de création est ici
       - Si on ajoute des règles (ex: limite de 100 tâches), on les met ici
       - Facile à tester et à maintenir
    
    3. RÉUTILISABILITÉ
       - Ce Use Case peut être appelé depuis :
         * Une API REST (FastAPI)
         * Une CLI
         * Un worker asynchrone
         * Un test unitaire
    
    EXEMPLE D'UTILISATION :
    
    # Dans un test :
    repository = FakeTodoRepository()
    use_case = CreateTodoUseCase(repository)
    todo = use_case.execute("Apprendre Clean Architecture")
    
    # Dans FastAPI :
    @app.post("/todos")
    def create_todo(request: TodoCreate):
        use_case = CreateTodoUseCase(get_repository())
        return use_case.execute(request.title, request.description)
    """
    
    def __init__(self, todo_repository: TodoRepository):
        """
        INJECTION DE DÉPENDANCE
        
        On injecte le repository via le constructeur.
        Cela permet de :
        - Utiliser n'importe quelle implémentation (InMemory, Postgres, etc.)
        - Tester facilement avec un FakeRepository
        - Respecter le Dependency Inversion Principle
        """
        self.todo_repository = todo_repository
    
    def execute(self, title: str, description: str = None) -> Todo:
        """
        Exécute le cas d'usage : créer une nouvelle tâche
        
        LOGIQUE APPLICATIVE :
        1. Créer l'entité Todo (validation automatique)
        2. Sauvegarder via le repository
        3. Retourner la tâche créée avec son ID
        
        Args:
            title: Le titre de la tâche
            description: La description optionnelle
        
        Returns:
            Todo: La tâche créée avec son ID assigné
        
        Raises:
            ValueError: Si le titre est invalide (géré par l'entité)
        """
        todo = Todo(title=title, description=description)
        
        saved_todo = self.todo_repository.save(todo)
        
        return saved_todo
