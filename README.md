# Smart Sales Predictor - Web Dashboard

## 📋 Résumé

**Smart Sales Predictor** est un tableau de bord web intelligent conçu pour analyser et prévoir les tendances des ventes à l'aide de modèles d'intelligence artificielle avancés. Ce projet offre une interface moderne et interactive permettant d'uploader des données de ventes, de visualiser les évolutions et la saisonnalité, et de générer des prédictions précises avec deux méthodes : Prophet (rapide et fiable) et LSTM (deep learning pour plus de précision). Construit avec FastAPI en backend et une interface web responsive en frontend, il remplace les solutions traditionnelles comme Streamlit par une approche plus performante et flexible, idéale pour les analystes et entreprises souhaitant optimiser leurs stratégies commerciales.

## 🚀 Démarrage rapide

### 1. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 2. Lancer le serveur

```bash
python -m uvicorn src.api.main_fastapi:app --reload --host 0.0.0.0 --port 8000
```

### 3. Accéder au dashboard

Ouvrez votre navigateur et allez à :
- **Dashboard Web**: http://localhost:8000/dashboard/index.html
- **API Documentation**: http://localhost:8000/docs

## 📈 Diagrammes UML

### Architecture Générale
```mermaid
graph TB
    subgraph "Frontend"
        A[Interface Web HTML/CSS/JS]
        B[Chart.js pour graphiques]
    end

    subgraph "Backend API"
        C[FastAPI Server]
        D[Endpoints REST]
    end

    subgraph "Modules Python"
        E[Data Ingestion]
        F[Preprocessing]
        G[EDA - Exploration]
        H[Training Prophet]
        I[Training LSTM]
        J[Prediction Engine]
    end

    subgraph "Modèles IA"
        K[Prophet Model]
        L[LSTM Model]
    end

    subgraph "Données"
        M[Fichiers CSV]
        N[Base de données]
    end

    A --> D
    D --> C
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    H --> K
    I --> L
    E --> M
    J --> N
```

### Diagramme de Séquence - Processus de Prédiction
```mermaid
sequenceDiagram
    participant U as Utilisateur
    participant F as Frontend
    participant A as API FastAPI
    participant P as Module Prediction
    participant M as Modèle IA

    U->>F: Upload CSV
    F->>A: POST /upload
    A->>A: Validation & Preprocessing
    A-->>F: Données validées

    U->>F: Configuration prédiction
    F->>A: POST /predict/prophet ou /predict/lstm
    A->>P: Appel module prédiction
    P->>M: Chargement modèle
    M-->>P: Prédictions générées
    P-->>A: Résultats
    A-->>F: Données prédites
    F-->>U: Affichage graphiques
```

## 🔄 Workflow

Le workflow typique d'utilisation du Smart Sales Predictor :

1. **Préparation des données** : Créez un fichier CSV avec colonnes `date` (YYYY-MM-DD) et `sales` (valeurs numériques).

2. **Démarrage du serveur** : Lancez l'application avec `uvicorn`.

3. **Upload des données** : Via l'interface web, uploadez votre CSV ou utilisez les données d'exemple.

4. **Exploration** : Visualisez les statistiques et graphiques de base (évolution, saisonnalité).

5. **Configuration des prédictions** : Choisissez la méthode (Prophet/LSTM), définissez les périodes et paramètres.

6. **Génération des prédictions** : Lancez l'analyse et affichez les résultats.

7. **Export/Intégration** : Utilisez les données prédites pour vos décisions commerciales.

```mermaid
graph TD
    A[Préparation CSV] --> B[Démarrage Serveur]
    B --> C[Upload Données]
    C --> D[Visualisation]
    D --> E[Configuration Prédiction]
    E --> F[Génération Prédictions]
    F --> G[Analyse Résultats]
```

## 📊 Fonctionnalités

### Interface Web Moderne
- ✨ Design glassmorphism avec animations fluides
- 📱 Responsive (mobile, tablet, desktop)
- 🎨 Thème sombre premium
- 🌈 Gradients et effets visuels modernes

### Upload de données
- 📁 Drag & drop de fichiers CSV
- 👀 Aperçu des données
- 📈 Statistiques automatiques

### Visualisations
- 📊 Graphique d'évolution des ventes
- 🌙 Analyse de saisonnalité mensuelle
- 📉 Graphiques interactifs avec Chart.js

### Prédictions
- 🔮 **Prophet**: Prédictions rapides et fiables
- 🧠 **LSTM**: Prédictions précises avec deep learning
- ⚙️ Configuration personnalisable (périodes, lookback)

## 📁 Structure du projet

```
smart-sales-predictor/
├── dashboard/
│   └── web/
│       ├── index.html    # Interface principale
│       ├── style.css     # Design moderne
│       └── app.js        # Logique frontend
├── src/
│   ├── api/
│   │   └── main_fastapi.py   # API Backend
│   ├── data_ingest.py
│   ├── preprocessing.py
│   ├── eda.py
│   ├── train_prophet.py
│   ├── train_lstm.py
│   └── predict.py
└── requirements.txt
```

## 🎯 Utilisation

1. **Préparez vos données CSV** avec 2 colonnes:
   - `date`: Date au format YYYY-MM-DD
   - `sales`: Valeur des ventes (numérique)

2. **Uploadez le fichier** via l'interface web (drag & drop ou clic)

3. **Visualisez** les graphiques générés automatiquement

4. **Choisissez une méthode** de prédiction (Prophet ou LSTM)

5. **Configurez** le nombre de jours à prévoir

6. **Lancez** la prédiction et visualisez les résultats

## 🔧 API Endpoints

- `POST /upload` - Upload et analyse du fichier CSV
- `POST /visualize/sales` - Données pour graphique des ventes
- `POST /visualize/seasonality` - Données de saisonnalité
- `POST /predict/prophet` - Prédictions avec Prophet
- `POST /predict/lstm` - Prédictions avec LSTM

## 🎨 Technologies utilisées

### Frontend
- HTML5 sémantique
- CSS3 avec variables et animations
- JavaScript vanilla (pas de framework)
- Chart.js pour les visualisations

### Backend
- FastAPI (API REST)
- Prophet (prédictions time series)
- TensorFlow/Keras (LSTM)
- Pandas, NumPy (traitement de données)

## 💡 Astuces

- Les fichiers CSV doivent avoir au moins 30 jours de données pour de bonnes prédictions
- Prophet est plus rapide mais LSTM peut être plus précis avec beaucoup de données
- Le lookback LSTM détermine combien de jours passés sont utilisés pour prédire
- Les graphiques sont interactifs : survolez pour voir les détails

## 🐛 Dépannage

### Le serveur ne démarre pas
```bash
# Vérifiez que toutes les dépendances sont installées
pip install -r requirements.txt

# Vérifiez que le port 8000 n'est pas déjà utilisé
netstat -ano | findstr :8000
```

### Erreur lors de l'upload
- Vérifiez que le fichier est bien au format CSV
- Assurez-vous qu'il contient les colonnes 'date' et 'sales'
- Les dates doivent être au format valide

### Les prédictions échouent
- Prophet nécessite au moins quelques semaines de données
- LSTM nécessite suffisamment de données (> lookback period)

## 📝 Notes

Ce dashboard remplace l'ancienne interface Streamlit avec une solution web moderne, plus rapide et plus flexible.
