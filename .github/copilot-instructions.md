# ETL Studio - AI Coding Assistant Instructions

## Project Overview

ETL Studio is een Python Flask-gebaseerde web applicatie voor multi-client ETL (Extract, Transform, Load) processing. Het systeem automatiseert data transformaties van **VDP (bronsysteem)** naar **TelloPort (doelsysteem)** met klant-specifieke mapping logica.

**Primary Client**: TaTa Steel (4 Excel files, 60+ sheets, 4 pipelines)
**Deployment**: Server `37.97.190.49:5001` (draait naast andere applicaties zonder conflict)

### Stakeholders & Systems
- **S4M**: Beheert VDP bronsysteem → levert Excel exports
- **TaTa**: Klant met custom requirements (product renamings, status mappings)
- **Erwin**: ETL architect die pipelines configureert
- **VDP → ETL Studio → TelloPort**: Data flow van bron naar doel systeem

## Architecture & Components

### Core ETL Pipeline
```
Upload → ExcelAnalyzer → TemplateEngine → TransformationEngine → JobManager → Output
```

**Key Modules** (in `backend/etl/`):
- `excel_analyzer.py`: Analyseert Excel/CSV bestanden, detecteert kolom types, patronen (dates, emails, codes), en genereert statistieken
- `template_engine.py`: Beheert JSON templates die column mappings en transformaties definiëren. Templates zijn herbruikbaar voor vergelijkbare bestanden
- `transformation_engine.py`: Voert pandas-gebaseerde transformaties uit via een plugin systeem (parse_date, to_number, trim, replace, etc.)
- `job_manager.py`: Lifecycle management voor ETL jobs met UUID tracking en JSON persistence in `data/jobs/`

### API Structure (Flask)
**Main entry**: `backend/main.py` op poort 5001
- `/api/upload` (POST): Upload Excel → auto-analyse → retourneert kolom details + sample data
- `/api/templates` (GET/POST): Template CRUD operations
- `/api/jobs` (POST): Creëer job met template config
- `/api/jobs/<id>/execute` (POST): Voer transformatie uit

### TaTa Data Flow (Real-World Example)
**Current Manual Process:**
1. S4M exports data from VDP → Excel downloads
2. OctoParse scrapes additional data
3. **Erwin handmatig**: VLOOKUP's, formules, copy-paste tussen 60+ sheets
4. TaTa requirements toegepast (product renamings, status mappings)
5. Output: `Tello_In_*` sheets klaar voor TelloPort import

**ETL Studio Automation:**
1. Upload VDP exports + OctoParse output → `data/uploads/`
2. ExcelAnalyzer detecteert structuren (4 files: Products, Equipment, Stock, Questionnaires)
3. TemplateEngine past TaTa-specifieke transformaties toe:
   - Product renaming: `Old_product_name` → `New_product_name`
   - Status mapping: `"In Use"` → `"equipment_in_use"` (31 mappings)
   - Multi-language: NL/EN/FR/DE field generation
   - Cross-file joins: Combineert data uit meerdere sheets/files
4. TransformationEngine genereert `Tello_In_Products`, `Tello_In_Equipment`, `Tello_In_Spot_Slot`, `Tello_In_Stock`
5. Output naar `data/processed/` → ready for TelloPort import

### The 4 TaTa Pipelines
1. **Products** (523 rows): EAN codes, multi-language names, categories, attributes
2. **Equipment** (6999 rows): Serial numbers, RFID tags, certificates, status tracking
3. **Spot/Slot/Stock** (17k slots, 3k stock): Vending machines, bin configuration, inventory
4. **Questionnaires** (17 items): Multi-language questions for equipment workflows

## Development Conventions

### File Organization
```
backend/
  main.py              # Flask app + routing
  etl/                 # Core modules (no cross-dependencies)
  requirements.txt     # Pandas, Flask, openpyxl
data/
  templates/           # JSON template files
  uploads/             # Uploaded Excel (gitignored)
  processed/           # Output files (gitignored)
logs/                  # etl_studio.log
```

### Python Patterns
- **Type hints** gebruiken: `def analyze(filepath: Path) -> Dict[str, Any]`
- **Logging**: Elke module heeft `logger = logging.getLogger(__name__)`. Log op INFO voor successen, ERROR voor failures
- **Error handling**: Try/except met logger.error() en re-raise voor API layer
- **Pandas usage**: Werk met DataFrames, gebruik `.copy()` voor transformaties om mutatie te vermijden
- **Path handling**: Gebruik `pathlib.Path` voor alle file operations

### Template JSON Schema (TaTa Multi-File Example)
```json
{
  "client": "tata",
  "pipeline": "products",
  "sources": [
    {
      "file": "TATA_Products_Equipments (3).xlsx",
      "sheet": "EAN_Datasheet",
      "alias": "ean_data"
    },
    {
      "file": "TATA_Products_Equipments (3).xlsx", 
      "sheet": "Catalogus_Excel_Download",
      "alias": "catalog"
    }
  ],
  "transformations": [
    {
      "type": "join",
      "left": "ean_data",
      "right": "catalog",
      "on": "product_sku",
      "how": "left"
    },
    {
      "type": "rename_products",
      "source_col": "Old_product_name",
      "target_col": "New_product_name",
      "mapping_file": "clients/tata/mappings/product_rename.json"
    },
    {
      "type": "multilanguage",
      "base_col": "product_name",
      "languages": ["nl", "en", "fr", "de"]
    }
  ],
  "output": {
    "sheet": "Tello_In_Products",
    "columns": ["product_ean", "product_sku", "product_type", "product_name", 
                "product_name_nl", "product_name_en", "product_name_fr", "product_name_de",
                "product_category_name", "certificate_code"]
  }
}
```

### Transformation Plugin System
Nieuwe transformaties toevoegen in `TransformationEngine`:
1. Voeg functie toe: `def _new_transform(self, series: pd.Series, params: Dict) -> pd.Series`
2. Register in `__init__`: `self.transformations['new_transform'] = self._new_transform`
3. Gebruik in template: `"transformation": "new_transform", "params": {...}`

## Critical Workflows

### Adding New Transformations
```python
# In transformation_engine.py
def _custom_transform(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
    """Your transformation logic"""
    return series.apply(lambda x: custom_logic(x, params))

# Register in __init__
self.transformations['custom_transform'] = self._custom_transform
```

### Pattern Detection
`ExcelAnalyzer._detect_string_pattern()` identificeert:
- ISO dates: `^\d{4}-\d{2}-\d{2}`
- Numeric strings: `^\d+$`
- Uppercase codes: `^[A-Z0-9]+$`
- Emails: bevat `@`

Voeg nieuwe patronen toe door regex patterns uit te breiden.

### Running Locally
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py  # Draait op http://localhost:5001
```

### Testing Upload
```powershell
curl -X POST -F "file=@test.xlsx" http://localhost:5001/api/upload
```

## Integration Points

- **Frontend**: (Nog te bouwen) React/Vue app die API consumeert voor file upload UI, template designer, job monitoring
- **Database**: JobManager gebruikt momenteel JSON file storage. Voor schaling: migreer naar SQLAlchemy met `sqlalchemy==2.0.23`
- **Queue System**: Requirements bevatten Celery/Redis voor async job processing (nog niet geïmplementeerd)

## Common Tasks

### Excel Upload Analysis Flow
1. POST naar `/api/upload` met multipart form data
2. File wordt opgeslagen in `UPLOAD_FOLDER`
3. `ExcelAnalyzer.analyze()` leest alle sheets met `pd.read_excel(sheet_name=None)`
4. Per sheet: detecteer column types, null counts, sample values, string patterns
5. Return JSON met volledige analyse voor frontend preview

### Creating Template from Analysis
```python
template = template_engine.generate_template_from_analysis(analysis, "my_template")
template_engine.create_template("my_template", template)
```

### Executing ETL Job
```python
job_id = job_manager.create_job({
    "source_file": "uploads/data.xlsx",
    "template": "my_template",
    "output_format": "xlsx"
})
result = job_manager.execute(job_id)
```

## Gotchas & Known Issues

- **Path handling**: `main.py` gebruikt relative paths (`../data/uploads`). Bij deployment vanuit andere directory: pas paths aan of gebruik absolute paths
- **Large files**: Max upload 100MB (`MAX_CONTENT_LENGTH`). Voor grotere files: implement chunked upload
- **CSV vs Excel**: CSV worden gelezen als single sheet genaamd "Sheet1"
- **Job persistence**: Jobs worden opgeslagen als JSON files. Bij server restart blijven jobs beschikbaar
- **Transformation order**: Transformaties worden sequentieel toegepast in volgorde van columns array

## VDP Data Sources (Real Downloads)

TaTa krijgt **5 VDP Excel exports** (geplaatst in `VDPFiles/tata/`):

1. **ProducteninTatasteelcatalogusfragment** (536 products, 7 cols)
   - Columns: Naam, Maat, Kleur, Nummer, Productnummer klant, Productgroep, Vragenlijst
   - Purpose: Product master data (both equipment & consumables)
   
2. **Apparaten** (7296 equipment, 16 cols)
   - Columns: Serienummer, Huidige status, Gelinkte tags, Certificaten, Product, Apparaat groep, etc.
   - Purpose: Equipment instances for LENDING process
   
3. **Mogelijkeunittypes** (53 machine types, 4 cols)
   - Columns: Omschrijving, Type, Rijen, Kolommen
   - Purpose: Vending machine configurations
   
4. **Eigenproductgroepen** (19 groups, 3 cols)
   - Purpose: Product category mapping
   
5. **Vendingvoorraadoverzicht** (1957 stock items, 15 cols)
   - Columns: Vending Machine, Type, Productnummer klant, Naam, Aantal, etc.
   - Purpose: Current stock in vending machines

**NOT in VDP downloads** (require OctoParse scraping):
- Detailed bin/slot configuration per vending machine
- Individual RFID tag details
- Certificate validity dates  
- User/badge data

## Golden Reference Files

The files in `Excel/` folder contain **tested & verified** Tello_In_* outputs:
- `TATA_Products_Equipments (3).xlsx`: Products + Equipment pipelines with all Transform sheets
- `SpotUnitSlotTaTaStock (5).xlsx`: Vending/Stock pipeline with slot configuration
- `Apparaat benaming V3.xlsx`: TaTa custom naming logic
- `Questionaire_TataV0.1.xlsx`: Questionnaire transformations

These show the **exact transformations** needed: VDP raw → Tello_In_* format

## Next Steps (Current Priorities)

1. ✅ **VDP files analyzed**: 5 downloads registered in `data/clients/tata/vdp_file_inventory.json`
2. ✅ **Data Quality Analyzer**: User pipeline with 13,313 users analyzed, 127 issues detected
3. ✅ **Validation Workflow**: S4M can review/correct/skip problematic records via UI
4. 🔄 **Build Users pipeline**: VDP Gebruikers → Validation → Tello_In_Users
5. ⏳ **Build Products pipeline**: VDP Catalogus → Tello_In_Products
6. ⏳ **Build Equipment pipeline**: VDP Apparaten → Tello_In_Equipment  
7. ⏳ **Build Stock pipeline**: VDP Vending + OctoParse → Tello_In_Stock
8. ⏳ **OctoParse integration**: Scrape missing data (slot config, tags, certificates)

## Data Validation & Correction Workflow

**For S4M (Data Steward):**
1. Upload VDP exports → ETL Studio detects quality issues
2. **Validation Screen** shows problematic records with options:
   - **Skip**: Exclude from import (invalid data)
   - **Fix**: Manually correct values
   - **Import**: Accept as-is (override warning)
3. Bulk actions available (auto-generate, skip all, etc.)
4. Save decisions → Generate clean output → Import to TelloPort

**API Endpoints:**
- `POST /api/validation/create` - Create validation session
- `GET /api/validation/<session_id>` - Get issues for UI display
- `POST /api/validation/<session_id>/apply` - Apply S4M decisions

**Validation Sessions:**
- Stored in `data/clients/<client>/validations/session_<id>.json`
- Track S4M decisions (skip/fix/import per record)
- Auditable: Who decided what, when

## Migration Timing Strategy

### THREE MIGRATION PERIODS

**1. NORMAL Period**
- Master data changes: ✅ Allowed
- Transactional data: ✅ Allowed
- Business as usual

**2. STAGING Period** (Slow Data Preparation)
- Master data changes: ⚠️ **Minimal only** (minimize changes for stability)
- Transactional data: ✅ Allowed (equipment status, stock still flowing)
- ETL Activities: Prepare all **slow data** pipelines
  - Users (13,313) - Master data
  - Products (523) - Master data
  - Product Groups (19) - Master data
  - Vending Config (17k slots) - Master data
  - Questionnaires (17) - Master data
- S4M Activities: Review validation issues, apply decisions (skip/fix/import)
- Output: Tello_In_* files staged for import (DO NOT IMPORT YET)

**3. CUTOVER Period** (Fast Data Capture)
- Master data changes: ❌ **FORBIDDEN**
- Transactional data: ❌ **FORBIDDEN**
- Complete VDP lockdown
- ETL Activities: Execute **fast data** pipelines to capture final state
  - **Equipment** (6,999) - ⚠️ **CRITICAL**: Download fresh export with current status (transactional!)
  - **Stock** (1,957) - Download fresh export with current levels (transactional!)
- TelloPort Limitation: Cannot update equipment status only → entire equipment must be reimported
- Import Sequence: Import slow data first, then fast data, then GO-LIVE

### STAGING PERIOD CHECKLIST
1. Announce STAGING - minimize VDP master data changes
2. Run slow data pipelines (Users, Products, Groups, Config, Questionnaires)
3. S4M reviews data quality issues
4. S4M applies validation decisions via UI
5. Generate all Tello_In_* files for slow data
6. Test import in TelloPort staging

### CUTOVER PERIOD CHECKLIST
1. Announce CUTOVER - complete VDP lockdown (master + transactional)
2. Download fresh Apparaten_*.xlsx (current equipment status)
3. Download fresh Vendingvoorraadoverzicht_*.xlsx (current stock levels)
4. Run fast data pipelines (Equipment, Stock)
5. Validate Tello_In_Equipment_FINAL.xlsx and Tello_In_Stock_FINAL.xlsx
6. Import slow data to TelloPort production
7. Import fast data to TelloPort production
8. GO-LIVE - switch users from VDP to TelloPort

See `data/clients/tata/migration_timing_strategy.json` for complete details.
