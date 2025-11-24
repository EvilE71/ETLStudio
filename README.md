# ETL Studio

Een visuele ETL (Extract, Transform, Load) tool speciaal ontworpen voor Excel bestandsverwerking en data transformatie.

## 📋 Overzicht

ETL Studio is een moderne web-applicatie waarmee je:
- Excel bestanden kunt uploaden en analyseren
- Automatisch templates kunt genereren op basis van data patronen
- ETL transformaties visueel kunt ontwerpen
- Herbruikbare templates kunt maken voor repetitieve taken
- Grote datasets efficiënt kunt verwerken

## 🏗️ Architectuur

```
ETLStudio/
├── backend/              # Python Flask API
│   ├── main.py          # Hoofdapplicatie entry point
│   ├── etl/             # ETL core modules
│   │   ├── excel_analyzer.py      # Analyseert Excel structuur
│   │   ├── template_engine.py     # Template management
│   │   ├── transformation_engine.py  # Data transformaties
│   │   └── job_manager.py         # Job lifecycle management
│   └── requirements.txt
├── frontend/            # Web UI (React/Vue - nog te implementeren)
├── config/              # Configuratie bestanden
├── data/
│   ├── templates/       # ETL templates (JSON)
│   ├── uploads/         # Geüploade Excel bestanden
│   └── processed/       # Verwerkte output
└── logs/               # Application logs
```

## 🚀 Quick Start

### Installatie

1. **Python environment opzetten:**
```powershell
cd C:\ETLStudio\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. **Server starten:**
```powershell
python main.py
```

De API draait nu op `http://localhost:5001`

### API Endpoints

| Endpoint | Method | Beschrijving |
|----------|--------|--------------|
| `/api/health` | GET | Health check |
| `/api/upload` | POST | Upload Excel bestand |
| `/api/templates` | GET | Lijst van templates |
| `/api/templates/<name>` | GET | Specifieke template ophalen |
| `/api/jobs` | POST | Nieuwe ETL job aanmaken |
| `/api/jobs/<id>` | GET | Job status opvragen |
| `/api/jobs/<id>/execute` | POST | Job uitvoeren |

## 🔧 Gebruik

### 1. Excel Bestand Uploaden

```bash
curl -X POST -F "file=@jouw_bestand.xlsx" http://localhost:5001/api/upload
```

Dit analyseert automatisch:
- Sheet namen en structuren
- Kolom types en patronen
- Data samples
- Null values en unieke waarden

### 2. Template Genereren

Op basis van de analyse wordt automatisch een template voorgesteld met:
- Column mappings
- Type conversies
- Aanbevolen transformaties

### 3. ETL Job Uitvoeren

Maak een job aan met de template en voer deze uit om data te transformeren.

## 🎯 Core Componenten

### ExcelAnalyzer
Analyseert Excel bestanden en detecteert:
- Data types (numeriek, text, datum, etc.)
- Data patronen (email, codes, ISO dates)
- Statistieken (min, max, mean voor numerieke data)
- Sample data voor preview

### TemplateEngine
Beheert ETL templates:
- Auto-generatie op basis van analyse
- Opslaan en laden van templates
- Template hergebruik voor vergelijkbare bestanden

### TransformationEngine
Voert transformaties uit:
- Type conversies (string → number, date parsing)
- String manipulaties (uppercase, lowercase, trim)
- Data cleaning (replace, split)
- Custom transformaties (uitbreidbaar)

### JobManager
Beheert ETL jobs:
- Job aanmaak en tracking
- Status monitoring
- Error handling
- Job history

## 🔌 Deployment

Server: `37.97.190.49`
Port: `5001` (geen conflict met andere applicaties)

### Production Setup
```powershell
# In productie gebruik maken van gunicorn of waitress
pip install waitress
waitress-serve --host=0.0.0.0 --port=5001 main:app
```

## 📝 Volgende Stappen

1. ✅ Backend API structure opgezet
2. ⏳ Upload Excel bestanden voor analyse
3. ⏳ Templates genereren op basis van echte data
4. ⏳ Frontend UI bouwen
5. ⏳ Deployment naar productie server

## 🤝 Development

Bij het werken aan ETL Studio:
- Gebruik `black` voor code formatting
- Run `pytest` voor tests
- Check logs in `logs/etl_studio.log`
- Templates worden opgeslagen als JSON in `data/templates/`

## 📊 Excel Template Voorbeelden

Zodra je Excel bestanden uploadt, worden automatisch templates gegenereerd. Een template definieert:
- Welke kolommen te mappen
- Welke transformaties toe te passen
- Output formaat
- Validatie regels

Upload je Excel bestanden om te beginnen!
