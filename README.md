# 🏗️ Clean Architecture avec FastAPI - Projet de Démonstration

## 📚 Qu'est-ce que la Clean Architecture ?

La **Clean Architecture** est un pattern architectural créé par Robert C. Martin (Uncle Bob) qui organise le code en couches concentriques, où les dépendances pointent toujours vers l'intérieur.

### 🎯 Objectifs Principaux

1. **Indépendance des frameworks** : Votre logique métier ne dépend pas de FastAPI, Django, etc.
2. **Testabilité** : Vous pouvez tester la logique métier sans base de données ni API
3. **Indépendance de l'UI** : Changez l'interface sans toucher à la logique
4. **Indépendance de la base de données** : Passez de PostgreSQL à MongoDB facilement
5. **Indépendance des services externes** : Changez d'API externe sans casser votre code

### 🔄 La Règle d'Or : Dependency Rule

**Les dépendances pointent toujours vers l'intérieur !**

```
┌─────────────────────────────────────────┐
│   Frameworks & Drivers (FastAPI, DB)   │  ← Couche externe
├─────────────────────────────────────────┤
│   Interface Adapters (Controllers, DB)  │  ← Adaptateurs
├─────────────────────────────────────────┤
│   Use Cases (Logique applicative)      │  ← Logique métier
├─────────────────────────────────────────┤
│   Entities (Règles métier)             │  ← Cœur du système
└─────────────────────────────────────────┘
```

## 📁 Structure du Projet

```
src/
├── domain/                 # 🎯 COUCHE 1 : Entities (Cœur métier)
│   ├── entities/          # Objets métier purs
│   └── repositories/      # Interfaces (contrats)
│
├── application/           # 🎯 COUCHE 2 : Use Cases
│   └── use_cases/        # Logique applicative
│
├── infrastructure/        # 🎯 COUCHE 3 : Interface Adapters
│   ├── repositories/     # Implémentations concrètes
│   └── database/         # Configuration DB
│
└── presentation/          # 🎯 COUCHE 4 : Frameworks & Drivers
    ├── api/              # Routes FastAPI
    ├── schemas/          # Modèles Pydantic
    └── dependencies/     # Injection de dépendances
```

## 🚀 Installation et Démarrage

### Prérequis
- Python 3.8+
- pip

### Installation

```bash
# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main.py
```

L'API sera disponible sur : http://localhost:8000

Documentation interactive : http://localhost:8000/docs

## 🎓 Comprendre les Couches

### 1️⃣ Domain (Entities) - Le Cœur
**Localisation** : `src/domain/`

**Rôle** : Contient les règles métier fondamentales de votre entreprise

**Caractéristiques** :
- ❌ Aucune dépendance externe
- ✅ Code pur Python
- ✅ Règles métier universelles

**Exemple** : La classe `Todo` définit ce qu'est une tâche, indépendamment de comment elle est stockée ou affichée.

### 2️⃣ Application (Use Cases) - La Logique
**Localisation** : `src/application/`

**Rôle** : Orchestre les règles métier pour accomplir des cas d'usage spécifiques

**Caractéristiques** :
- ✅ Dépend uniquement du Domain
- ✅ Définit "comment" utiliser les entités
- ❌ Ne connaît pas FastAPI, SQL, etc.

**Exemple** : `CreateTodoUseCase` sait comment créer une tâche en utilisant l'entité Todo et le repository.

### 3️⃣ Infrastructure (Interface Adapters) - Les Adaptateurs
**Localisation** : `src/infrastructure/`

**Rôle** : Implémente les interfaces définies dans le Domain

**Caractéristiques** :
- ✅ Implémente les contrats du Domain
- ✅ Gère la persistance des données
- ✅ Peut être remplacé facilement

**Exemple** : `InMemoryTodoRepository` stocke les tâches en mémoire, mais on pourrait créer `PostgresTodoRepository` sans changer le reste.

### 4️⃣ Presentation (Frameworks & Drivers) - L'Interface
**Localisation** : `src/presentation/`

**Rôle** : Expose l'application au monde extérieur (API REST)

**Caractéristiques** :
- ✅ Utilise FastAPI
- ✅ Convertit les requêtes HTTP en appels de Use Cases
- ✅ Transforme les réponses en JSON

**Exemple** : Les routes FastAPI appellent les Use Cases et retournent du JSON.

## 🔍 Flux de Données - Exemple Concret

Quand un utilisateur crée une tâche via `POST /todos` :

```
1. 📥 HTTP Request (JSON)
   ↓
2. 🎯 Presentation Layer (FastAPI Route)
   - Valide avec Pydantic
   - Convertit en objet Python
   ↓
3. 💼 Use Case Layer
   - Applique la logique métier
   - Crée une entité Todo
   ↓
4. 🗄️ Infrastructure Layer
   - Sauvegarde dans la DB
   ↓
5. 📤 HTTP Response (JSON)
```

## 💡 Pourquoi cette Architecture ?

### ✅ Avantages

1. **Testabilité Maximale**
   ```python
   # Vous pouvez tester les Use Cases sans base de données !
   use_case = CreateTodoUseCase(FakeTodoRepository())
   result = use_case.execute(...)
   ```

2. **Changement de Technologie Facile**
   - Remplacer FastAPI par Flask ? → Changez seulement `presentation/`
   - Passer de SQLite à PostgreSQL ? → Changez seulement `infrastructure/`

3. **Logique Métier Protégée**
   - Le cœur de votre application est isolé
   - Les détails techniques ne "contaminent" pas votre logique

4. **Équipes Parallèles**
   - Une équipe sur le Domain/Use Cases
   - Une autre sur l'Infrastructure
   - Une troisième sur la Presentation

### ⚠️ Inconvénients

1. **Plus de Code** : Plus de fichiers et de classes
2. **Courbe d'Apprentissage** : Nécessite de comprendre le pattern
3. **Overkill pour Petits Projets** : Un CRUD simple n'a pas besoin de ça

## 🎯 Quand Utiliser Clean Architecture ?

### ✅ Utilisez-la si :
- Projet à long terme (> 6 mois)
- Équipe de plusieurs développeurs
- Logique métier complexe
- Besoin de changer de technologie
- Tests automatisés importants

### ❌ Ne l'utilisez pas si :
- Prototype rapide
- Projet personnel simple
- CRUD basique sans logique
- Deadline très courte

## 📖 Ressources Supplémentaires

- [Clean Architecture - Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Documentation FastAPI](https://fastapi.tiangolo.com/)

## 🧪 Tester l'API

```bash
# Créer une tâche
curl -X POST "http://localhost:8000/todos" \
  -H "Content-Type: application/json" \
  -d '{"title": "Apprendre Clean Architecture", "description": "Comprendre les concepts"}'

# Lister les tâches
curl "http://localhost:8000/todos"

# Obtenir une tâche
curl "http://localhost:8000/todos/1"

# Compléter une tâche
curl -X PATCH "http://localhost:8000/todos/1/complete"

# Supprimer une tâche
curl -X DELETE "http://localhost:8000/todos/1"
```

---

**🎓 Conseil** : Explorez le code en commençant par `domain/entities/todo.py`, puis remontez vers les couches externes !
