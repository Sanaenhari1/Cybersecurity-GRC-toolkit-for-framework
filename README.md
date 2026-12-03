# 🛡️ CyberGRC – Framework Crosswalk & Gap Analysis Toolkit

**CyberGRC** est un outil de cybersécurité développé en Python pour faciliter la gestion de la conformité (GRC – Governance, Risk and Compliance), l'évaluation des contrôles de sécurité et l'analyse des écarts par rapport à plusieurs référentiels de cybersécurité.

Le projet permet de centraliser un catalogue de contrôles de sécurité, de les associer à différents frameworks, d'évaluer leur niveau de conformité, d'identifier les risques et de préparer des plans de remédiation.

L'objectif est de proposer une solution simple, modulaire et évolutive pour accompagner les activités d'audit SSI et de gestion des risques.

---

## 🎯 Objectifs du projet

CyberGRC vise à :

- Centraliser les contrôles de sécurité dans un catalogue unique.
- Faciliter le rapprochement (*Framework Crosswalk*) entre plusieurs référentiels.
- Évaluer le niveau de conformité d'une organisation.
- Identifier les écarts (*Gap Analysis*) et les points faibles.
- Évaluer et prioriser les risques de cybersécurité.
- Définir et suivre des actions correctives.
- Générer des rapports d'audit au format PDF.

## ✨ Fonctionnalités principales

### 1. Security Controls Management
Gestion d'un catalogue centralisé de contrôles de sécurité couvrant plusieurs domaines :

- Identity and Access Management (IAM)
- Access Control
- Network Security
- Data Protection
- Vulnerability Management
- Incident Response
- Business Continuity
- Security Monitoring
- Governance
- Third-Party Risk Management

### 2. Framework Crosswalk

Association des contrôles internes avec plusieurs référentiels de cybersécurité :

| Framework | Version |
|---|---|
| ISO/IEC 27001 | 2022 |
| NIS2 | 2022 |
| NIST Cybersecurity Framework | 2.0 |
| ANSSI | 2017 |

Cette fonctionnalité permet de visualiser les correspondances entre les contrôles et les exigences des différents référentiels.

### 3. Compliance Assessment

Évaluation des contrôles de sécurité selon cinq statuts :

- `COMPLIANT`
- `PARTIALLY_COMPLIANT`
- `NON_COMPLIANT`
- `NOT_ASSESSED`
- `NOT_APPLICABLE`

Chaque évaluation peut être associée à une organisation, un constat d'audit, un évaluateur et des références de preuves.

### 4. Gap Analysis

Analyse des écarts entre les contrôles attendus et leur niveau de mise en œuvre.

L'outil permet de :

- Identifier les contrôles non conformes.
- Détecter les contrôles partiellement conformes.
- Visualiser les constats associés.
- Calculer un indicateur de conformité.

### 5. Risk Assessment

Évaluation des risques à partir de deux critères :

- Likelihood (probabilité)
- Impact (gravité)

Le score est calculé selon la formule :

**Risk Score = Likelihood × Impact**

| Score | Niveau |
|---|---|
| 1–4 | LOW |
| 5–9 | MEDIUM |
| 10–16 | HIGH |
| 17–25 | CRITICAL |

Cette méthode permet de hiérarchiser les risques et de faciliter leur traitement.

### 6. Remediation Plan

Gestion des actions correctives associées aux risques identifiés.

Chaque action peut contenir :

- Une description de l'action.
- Un responsable (*Owner*).
- Une date limite (*Due Date*).
- Un statut de progression.

Statuts disponibles :

- `OPEN`
- `IN_PROGRESS`
- `COMPLETED`
- `CANCELLED`

### 7. PDF Audit Reporting

Génération de rapports PDF comprenant notamment :

- Informations générales sur l'organisation.
- Synthèse des évaluations.
- Référentiels et correspondances.
- Résultats de la Gap Analysis.
- Analyse des risques.
- Plan de remédiation.

---

## 🏗️ Architecture du projet

```text
CyberGRC/
│
├── data/
│   ├── controls.csv
│   └── frameworks.csv
│
├── database/
│   ├── schema.sql
│   └── grc_database.db
│
├── mappings/
│   └── framework_mappings.csv
│
├── reports/
│
├── src/
│   ├── init_db.py
│   ├── controls_manager.py
│   ├── mapping_manager.py
│   ├── assessment_manager.py
│   ├── gap_analysis.py
│   ├── risk_manager.py
│   ├── remediation_manager.py
│   └── report_generator.py
│
├── docs/
├── templates/
├── tests/
├── .gitignore
└── README.md
```

## 🛠️ Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python 3 | Développement de l'application |
| SQLite | Stockage des données |
| SQL | Gestion et interrogation des données |
| CSV | Importation des contrôles et frameworks |
| ReportLab | Génération des rapports PDF |
| Git & GitHub | Gestion de versions et publication |
| Kali Linux | Environnement de développement |

## ⚙️ Installation

### Prérequis

- Python 3.10 ou supérieur
- Git
- Kali Linux ou un environnement Linux compatible

### 1. Cloner le dépôt

```bash
git clone https://github.com/Sanaenhari1/Cybersecurity-GRC-toolkit-for-framework.git
```

### 2. Accéder au projet

```bash
cd Cybersecurity-GRC-toolkit-for-framework
```

### 3. Créer un environnement virtuel

```bash
python3 -m venv .venv
```

### 4. Activer l'environnement

```bash
source .venv/bin/activate
```

### 5. Installer la dépendance PDF

```bash
pip install reportlab
```

## 🚀 Utilisation

Exécuter les modules dans l'ordre suivant pour initialiser et utiliser l'application.

**Étape 1 – Initialiser la base de données**

```bash
python src/init_db.py
```

**Étape 2 – Importer les contrôles de sécurité**

```bash
python src/controls_manager.py
```

**Étape 3 – Importer les frameworks et leurs correspondances**

```bash
python src/mapping_manager.py
```

**Étape 4 – Effectuer les évaluations de conformité**

```bash
python src/assessment_manager.py
```

**Étape 5 – Effectuer la Gap Analysis**

```bash
python src/gap_analysis.py
```

**Étape 6 – Analyser les risques**

```bash
python src/risk_manager.py
```

**Étape 7 – Gérer les actions correctives**

```bash
python src/remediation_manager.py
```

**Étape 8 – Générer le rapport PDF**

```bash
python src/report_generator.py
```

Les rapports générés sont enregistrés dans le répertoire `reports/`.

---

## 🔄 Workflow global

```text
Security Controls
       |
       v
Framework Mapping
       |
       v
Compliance Assessment
       |
       v
Gap Analysis
       |
       v
Risk Assessment
       |
       v
Remediation Plan
       |
       v
PDF Audit Report
```

## 📊 Exemple de scénario

Une organisation fictive nommée **AtlasTech** souhaite évaluer la sécurité de son système d'information.

CyberGRC permet de :

1. Sélectionner les contrôles de sécurité à évaluer.
2. Associer ces contrôles aux exigences des frameworks.
3. Enregistrer les résultats de l'audit.
4. Identifier les contrôles non conformes.
5. Évaluer les risques associés.
6. Définir des actions correctives.
7. Générer un rapport PDF présentant les résultats.

## 🔐 Sécurité et bonnes pratiques

- Les données de démonstration ne doivent pas contenir d'informations confidentielles.
- Les bases de données locales et les rapports générés ne doivent pas être publiés sans vérification.
- Les preuves d'audit doivent être stockées de manière sécurisée.
- Les correspondances entre frameworks sont indicatives et doivent être vérifiées avec les publications officielles.
- Les résultats produits par CyberGRC constituent des indicateurs d'aide à l'analyse et ne représentent pas une certification officielle ni une conclusion juridique de conformité.

## 🚧 Perspectives d'évolution

Plusieurs améliorations peuvent être envisagées :

- Interface web avec Flask ou FastAPI.
- Dashboard interactif de conformité.
- Importation et exportation avancées des évaluations.
- Gestion des utilisateurs et des rôles (RBAC).
- Suivi automatisé des échéances de remédiation.
- Visualisation graphique des risques.
- Ajout de nouveaux frameworks et référentiels.
- Gestion avancée des preuves d'audit.

## 👩‍💻 Auteur

**Sanae Nhari**

Cybersecurity | Governance, Risk & Compliance (GRC)

GitHub: [@Sanaenhari1](https://github.com/Sanaenhari1)

---

*CyberGRC – A Python-based toolkit for cybersecurity governance, risk assessment, compliance evaluation and framework mapping.*

