from typing import List
from fastapi import APIRouter, HTTPException, Depends, status

from src.presentation.schemas import TodoCreate, TodoResponse
from src.application.use_cases import (
    CreateTodoUseCase,
    GetTodoUseCase,
    ListTodosUseCase,
    CompleteTodoUseCase,
    DeleteTodoUseCase,
)
from src.presentation.dependencies import (
    get_create_todo_use_case,
    get_get_todo_use_case,
    get_list_todos_use_case,
    get_complete_todo_use_case,
    get_delete_todo_use_case,
)


router = APIRouter(prefix="/todos", tags=["Todos"])


@router.post(
    "",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une nouvelle tâche",
    description="Crée une nouvelle tâche avec un titre et une description optionnelle"
)
def create_todo(
    todo_data: TodoCreate,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
) -> TodoResponse:
    """
    🎯 ROUTE FASTAPI - Couche 4 (Presentation)
    
    Cette route est le POINT D'ENTRÉE de l'application.
    
    FLUX DE DONNÉES :
    1. 📥 Requête HTTP POST avec JSON
    2. ✅ Pydantic valide automatiquement (TodoCreate)
    3. 🔌 FastAPI injecte le Use Case (Depends)
    4. 💼 Le Use Case exécute la logique métier
    5. 📤 La réponse est convertie en JSON (TodoResponse)
    
    POURQUOI C'EST PROPRE ?
    
    - La route ne contient AUCUNE logique métier
    - Elle fait juste le lien entre HTTP et Use Cases
    - On pourrait créer une CLI qui appelle le même Use Case
    - Facile à tester : mock le Use Case
    
    GESTION D'ERREURS :
    
    Si le titre est invalide, l'entité Todo lève une ValueError.
    On la capture et on retourne une erreur HTTP 400.
    """
    try:
        todo = use_case.execute(
            title=todo_data.title,
            description=todo_data.description
        )
        
        return TodoResponse.model_validate(todo)
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "",
    response_model=List[TodoResponse],
    summary="Lister toutes les tâches",
    description="Récupère la liste complète de toutes les tâches"
)
def list_todos(
    use_case: ListTodosUseCase = Depends(get_list_todos_use_case)
) -> List[TodoResponse]:
    """
    🎯 ROUTE - Lister toutes les tâches
    
    SIMPLE ET PROPRE :
    - Appelle le Use Case
    - Convertit les entités en schémas Pydantic
    - FastAPI sérialise en JSON automatiquement
    """
    todos = use_case.execute()
    
    return [TodoResponse.model_validate(todo) for todo in todos]


@router.get(
    "/{todo_id}",
    response_model=TodoResponse,
    summary="Récupérer une tâche",
    description="Récupère une tâche spécifique par son ID"
)
def get_todo(
    todo_id: int,
    use_case: GetTodoUseCase = Depends(get_get_todo_use_case)
) -> TodoResponse:
    """
    🎯 ROUTE - Récupérer une tâche par ID
    
    GESTION DU 404 :
    Si la tâche n'existe pas, on retourne une erreur HTTP 404.
    """
    todo = use_case.execute(todo_id)
    
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tâche avec l'ID {todo_id} non trouvée"
        )
    
    return TodoResponse.model_validate(todo)


@router.patch(
    "/{todo_id}/complete",
    response_model=TodoResponse,
    summary="Marquer une tâche comme complétée",
    description="Change le statut d'une tâche à 'complétée'"
)
def complete_todo(
    todo_id: int,
    use_case: CompleteTodoUseCase = Depends(get_complete_todo_use_case)
) -> TodoResponse:
    """
    🎯 ROUTE - Compléter une tâche
    
    LOGIQUE MÉTIER DÉLÉGUÉE :
    - La route ne fait que appeler le Use Case
    - Le Use Case orchestre
    - L'entité Todo contient la vraie logique (mark_as_completed)
    
    C'est ça, la séparation des responsabilités ! 🎯
    """
    todo = use_case.execute(todo_id)
    
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tâche avec l'ID {todo_id} non trouvée"
        )
    
    return TodoResponse.model_validate(todo)


@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une tâche",
    description="Supprime définitivement une tâche"
)
def delete_todo(
    todo_id: int,
    use_case: DeleteTodoUseCase = Depends(get_delete_todo_use_case)
) -> None:
    """
    🎯 ROUTE - Supprimer une tâche
    
    STATUT HTTP 204 :
    - 204 No Content = Succès sans corps de réponse
    - Si la tâche n'existe pas, on retourne 404
    """
    deleted = use_case.execute(todo_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tâche avec l'ID {todo_id} non trouvée"
        )
