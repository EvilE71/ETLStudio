# TaTa ETL Studio - Architecture Document

## System Context

### Stakeholders
- **S4M**: Beheert VDP bronsysteem, levert data exports
- **TaTa**: Klant met specifieke transformatie requirements (product renamings, custom mappings)
- **Erwin**: ETL architect, configureert en onderhoudt ETL pipelines

### Systems
- **VDP** (Bronsysteem): Bron van product, equipment, stock data
- **TelloPort** (Doelsysteem): Target systeem voor geïmporteerde data
- **ETL Studio**: Transformatie layer tussen VDP en TelloPort

## Current State (Manual)

```
VDP Downloads → Excel Files → Manual Excel Formulas → Tello_In_* Sheets → TelloPort Import
                     ↓
                OctoParse Scraping
                     ↓
                TaTa Requirements (mappings, renamings)
```

**Pain Points:**
- Handmatige VLOOKUP's en formules (foutgevoelig)
- Copy-paste tussen sheets
- Herhalen bij elke nieuwe data refresh
- Moeilijk te onderhouden bij wijzigingen

## Target State (Automated)

```
┌─────────────┐
│ VDP System  │ ← S4M beheert
└──────┬──────┘
       │ Excel Download
       ↓
┌─────────────────────────────────────────────┐
│          ETL STUDIO                         │
├─────────────────────────────────────────────┤
│                                             │
│  INPUT LAYER                                │
│  ├── VDP Downloads (Excel/CSV)              │
│  ├── OctoParse Output                       │
│  └── TaTa Mapping Tables                    │
│                                             │
│  TRANSFORMATION LAYER                       │
│  ├── Product Renaming (TaTa specifiek)      │
│  ├── Status Mapping (NL → EN)              │
│  ├── Multi-language Generation              │
│  ├── Cross-file Lookups                     │
│  └── Certificate Processing                 │
│                                             │
│  OUTPUT LAYER                               │
│  ├── Tello_In_Products (523 rows)           │
│  ├── Tello_In_Equipment (6999 rows)         │
│  ├── Tello_In_Spot_Slot (17k rows)          │
│  └── Tello_In_Stock (3k rows)               │
│                                             │
└─────────────────────────────────────────────┘
       │ TelloPort Import Format
       ↓
┌─────────────┐
│  TelloPort  │ ← Data geïmporteerd
└─────────────┘
```

## Data Pipelines

### Pipeline 1: Products (523 producten)
**Sources:**
- `EAN_Datasheet`: Product master data
- `Catalogus_Excel_Download`: VDP catalog
- `Benamingen_Leen`/`Benamingen_Koop`: TaTa custom naming

**Transformations:**
- Product renaming: Old_product_name → New_product_name (TaTa requirements)
- Multi-language: Generate NL/EN/FR/DE variants
- Attribute mapping
- Category assignment

**Output:** `Tello_In_Products` (42 columns)

### Pipeline 2: Equipment (6999 apparaten)
**Sources:**
- `Apparaten_Excel_Download`: VDP equipment exports
- `Tags_Excel_Download`: RFID tag data
- `certificaten_excel_Download`: Certificate validity
- `Tag_DataSheet`: Combined tag/equipment data

**Transformations:**
- Status mapping: "In Use" → "equipment_in_use" (31 mappings)
- Certificate linking (geldig van/tot)
- Equipment group assignment
- Serial number validation

**Output:** `Tello_In_Equipment` (29 columns)

### Pipeline 3: Spot/Slot/Stock (Vending Machines)
**Sources:**
- `Machine_unit_Details`: Vending machine configuration
- `Bin_Config_Oude_Tabel`: Bin/slot assignments
- `Raw_In_Stock_LocatieBeheer`: Stock levels

**Transformations:**
- Module/slot hierarchy building
- XY coordinates mapping
- Stock level calculations
- Product-to-slot assignments

**Output:** 
- `Tello_In_Spot_Slot` (22 columns, 17k rows)
- `Tello_In_Stock` (30 columns, 3k rows)

### Pipeline 4: Questionnaires
**Sources:**
- `Raw_In_Vragenlijsten_Producten`: Question definitions

**Transformations:**
- Multi-language question generation
- Answer option mapping

**Output:** `Tello_Out_Questionaire` (12 columns)

## Client-Specific Customization

### TaTa Customizations
1. **Product Renaming**: Custom mapping table voor artikel namen
2. **Status Mapping**: 31 custom status codes
3. **Certificate Logic**: Equipment certification requirements
4. **Multi-tenant Ready**: Andere klanten hebben andere mappings

### Configuration Storage
```
data/
  clients/
    tata/
      config.json           # Client metadata
      mappings/
        product_rename.json # Old → New product names
        status_mapping.json # Status codes NL → EN
        categories.json     # Category mappings
      templates/
        products_pipeline.json
        equipment_pipeline.json
        stock_pipeline.json
```

## Implementation Phases

### Phase 1: Core Infrastructure ✅
- [x] Project structure
- [x] Base ETL modules (analyzer, template engine, transformation engine)
- [x] API endpoints
- [x] File upload handling

### Phase 2: TaTa Products Pipeline 🔄 (CURRENT)
- [ ] Multi-file input support
- [ ] Product renaming transformation
- [ ] Multi-language field generation
- [ ] Cross-sheet VLOOKUP equivalent
- [ ] Generate Tello_In_Products output

### Phase 3: TaTa Equipment Pipeline
- [ ] Status mapping transformation
- [ ] Certificate date handling
- [ ] RFID tag linking
- [ ] Generate Tello_In_Equipment output

### Phase 4: Stock/Slot Pipeline
- [ ] Vending machine module parsing
- [ ] Slot hierarchy building
- [ ] Stock level tracking

### Phase 5: Multi-Client Support
- [ ] Client configuration system
- [ ] Template inheritance (base + client-specific)
- [ ] Client selection in UI

## Technical Decisions

### Why Python/Pandas?
- Excel manipulation (openpyxl)
- Complex data transformations
- CSV/Excel interoperability
- Familiar voor data engineers

### Why JSON Templates?
- Human-readable
- Version controllable (Git)
- Easy to share tussen teams
- Klant-specifiek zonder code changes

### Why Flask API?
- Lightweight
- Easy deployment
- RESTful voor toekomstige UI
- Compatible met bestaande infrastructuur (poort 5001)

## Deployment Strategy

### Development
- Local: `python main.py` (localhost:5001)
- Testing met TaTa sample data

### Production
- Server: 37.97.190.49:5001
- Naast andere applicaties (geen conflict)
- Systemd service of Windows service
- Log naar `logs/etl_studio.log`

## Success Criteria

✅ **Voor Erwin:**
- Upload Excel → Click button → Download Tello_In_* output
- Tijd besparing: van uren → minuten
- Minder fouten door automatisering

✅ **Voor TaTa:**
- Snellere updates bij data refreshes
- Consistente output formaat
- Traceable transformations

✅ **Voor S4M:**
- Geen wijzigingen aan VDP systeem
- Standaard Excel export formaat blijft werken
