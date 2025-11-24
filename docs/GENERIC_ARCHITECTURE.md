# ETL Studio - Generic Architecture Analysis

## Current State (TaTa-Specific)
- Hard-coded column mappings in JSON
- Client-specific transformations (product_rename, status_mapping)
- Manual template creation
- VDP → TelloPort specific logic

## Vision: Generic Multi-Project ETL Platform

### Core Principles
1. **AI-Assisted Mapping Discovery** - Analyze source/target, suggest mappings
2. **Template-Driven Transformations** - Reusable transformation library
3. **Multi-Tenant Architecture** - Projects isolated, shared infrastructure
4. **Learning System** - Improve mappings based on user corrections

---

## Architecture: 4-Layer Design

### Layer 1: DATA INGESTION (Generic)
```
┌─────────────────────────────────────────────────┐
│ Universal File Analyzer                         │
│ - Excel, CSV, JSON, XML, Database               │
│ - Auto-detect schema, data types, patterns     │
│ - Statistical profiling (nulls, uniques, etc)  │
│ - Sample data extraction                       │
└─────────────────────────────────────────────────┘
```

**Key Components:**
- `UniversalAnalyzer` - Detects any file format
- `SchemaInferencer` - Discovers columns, types, relationships
- `DataProfiler` - Statistics, quality metrics
- `PatternDetector` - Dates, emails, codes, IDs

**Current Implementation:** ✅ `excel_analyzer.py` (70% there)

---

### Layer 2: AI-ASSISTED MAPPING (New)
```
┌─────────────────────────────────────────────────┐
│ Intelligent Mapping Engine                     │
│ - Column name similarity (fuzzy matching)      │
│ - Data type compatibility                      │
│ - Sample data comparison                       │
│ - User feedback learning                       │
└─────────────────────────────────────────────────┘
```

**AI Mapping Strategies:**

**A. Semantic Similarity (Column Names)**
```python
Source: "Badge code" → Target: "user_badge"
Similarity: 0.85 (fuzzy match + semantic understanding)

Source: "Serienummer" → Target: "equipment_serial_number"  
Similarity: 0.78 (multi-language aware)
```

**B. Data Type Matching**
```python
Source: "Aantal" (int) → Target: "stock_quantity" (int) ✅
Source: "Naam" (string) → Target: "stock_quantity" (int) ❌
```

**C. Sample Data Analysis**
```python
Source: "Status" values = ["In Use", "Available"]
Target: "equipment_state" values = ["equipment_in_use", "equipment_available"]
→ AI suggests: "Looks like status mapping needed"
```

**D. Relationship Detection**
```python
Source: "EAN" appears in Products AND Equipment
Target: "product_ean" in both tables
→ AI suggests: "This is a foreign key relationship"
```

**Implementation:**
```python
class IntelligentMapper:
    def suggest_mappings(self, source_schema, target_schema):
        """AI-powered mapping suggestions."""
        suggestions = []
        
        for source_col in source_schema:
            # 1. Fuzzy name matching
            name_matches = self._fuzzy_match(source_col.name, target_schema)
            
            # 2. Data type compatibility
            type_matches = self._type_compatible(source_col, target_schema)
            
            # 3. Sample data similarity
            data_matches = self._compare_samples(source_col, target_schema)
            
            # 4. Combine scores
            best_match = self._weighted_score(name_matches, type_matches, data_matches)
            
            suggestions.append({
                "source": source_col.name,
                "target": best_match.name,
                "confidence": best_match.score,
                "reason": best_match.explanation
            })
        
        return suggestions
```

---

### Layer 3: TEMPLATE ENGINE (Enhanced)
```
┌─────────────────────────────────────────────────┐
│ Dynamic Template System                         │
│ - AI-generated initial templates               │
│ - User-editable mappings                        │
│ - Transformation library (reusable)            │
│ - Version control & rollback                   │
└─────────────────────────────────────────────────┘
```

**Template Format (Generic):**
```json
{
  "project": "tata_vdp_to_telloport",
  "version": "1.0",
  "ai_generated": true,
  "confidence_score": 0.87,
  
  "source": {
    "type": "excel",
    "file": "Gebruikers_*.xlsx",
    "sheet": "Sheet1",
    "detected_schema": { ... }
  },
  
  "target": {
    "type": "excel", 
    "file": "Tello_In_Users.xlsx",
    "sheet": "Tello_In_Users",
    "required_schema": { ... }
  },
  
  "mappings": [
    {
      "source_column": "Badge code",
      "target_column": "user_badge",
      "confidence": 0.92,
      "ai_suggested": true,
      "user_approved": true,
      "transformation": "trim_uppercase"
    }
  ],
  
  "transformations": [
    {
      "name": "status_mapping",
      "type": "lookup",
      "mapping_file": "clients/tata/status_mapping.json",
      "ai_generated": false
    }
  ]
}
```

**Transformation Library (Reusable):**
```python
TRANSFORMATION_CATALOG = {
    "trim": {"category": "cleaning", "params": []},
    "uppercase": {"category": "cleaning", "params": []},
    "date_parse": {"category": "conversion", "params": ["format"]},
    "lookup_mapping": {"category": "business_logic", "params": ["mapping_file"]},
    "concatenate": {"category": "calculation", "params": ["fields", "separator"]},
    "calculate_xy": {"category": "calculation", "params": ["width_field", "height_field"]},
    "multi_language": {"category": "localization", "params": ["base_field", "languages"]}
}
```

---

### Layer 4: EXECUTION ENGINE (Generic)
```
┌─────────────────────────────────────────────────┐
│ Universal Transformation Engine                 │
│ - Template-driven execution                     │
│ - Pandas-based transformations                 │
│ - Validation & error handling                  │
│ - Progress tracking & logging                  │
└─────────────────────────────────────────────────┘
```

**Generic Executor:**
```python
class UniversalETL:
    def execute(self, template_file: Path, source_file: Path):
        """Execute ANY ETL based on template."""
        
        # 1. Load template
        template = self.load_template(template_file)
        
        # 2. Load source data
        df_source = self.load_data(source_file, template['source'])
        
        # 3. Apply mappings
        df_mapped = self.apply_mappings(df_source, template['mappings'])
        
        # 4. Apply transformations
        df_transformed = self.apply_transformations(df_mapped, template['transformations'])
        
        # 5. Validate output
        validation_results = self.validate(df_transformed, template['target'])
        
        # 6. Save output
        self.save_output(df_transformed, template['target'])
        
        return {
            "success": True,
            "records": len(df_transformed),
            "validation": validation_results
        }
```

---

## User Workflow (Generic)

### Step 1: Upload Files
```
User uploads:
- Source file(s): VDP exports, database dumps, CSVs
- Target template (optional): Expected output structure
```

### Step 2: AI Analysis
```
AI analyzes:
✓ Source schema detected: 15 columns, 13,313 records
✓ Target schema (if provided): 8 columns required
✓ Suggested mappings: 12/15 columns matched (80% confidence)
⚠ 3 columns need manual mapping
⚠ 127 data quality issues detected
```

### Step 3: Review & Edit
```
UI shows:
┌────────────────────────────────────────────────┐
│ SOURCE              CONFIDENCE  TARGET         │
├────────────────────────────────────────────────┤
│ Badge code          92% ✓       user_badge     │
│ Naam                88% ✓       user_name      │
│ E-mail              95% ✓       user_email     │
│ Gebruikersnaam      45% ⚠       ??? (unmapped)│
└────────────────────────────────────────────────┘

User actions:
- Accept AI suggestions
- Edit mappings (drag & drop)
- Add transformations (dropdown)
- Save as reusable template
```

### Step 4: Execute & Validate
```
ETL runs:
✓ 13,313 records loaded
✓ Mappings applied
✓ Transformations executed
⚠ 127 validation issues (review screen)
✓ Output generated: Tello_In_Users.xlsx
```

---

## Database Schema (Multi-Project)

### Projects Table
```sql
CREATE TABLE projects (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    description TEXT,
    source_system VARCHAR(100),  -- "VDP", "SAP", "Custom"
    target_system VARCHAR(100),  -- "TelloPort", "Salesforce"
    created_at TIMESTAMP,
    created_by VARCHAR(100)
);
```

### Templates Table
```sql
CREATE TABLE templates (
    id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(id),
    name VARCHAR(255),
    version INTEGER,
    template_json JSONB,  -- Full template config
    ai_confidence FLOAT,
    user_approved BOOLEAN,
    created_at TIMESTAMP
);
```

### Mappings Table
```sql
CREATE TABLE column_mappings (
    id UUID PRIMARY KEY,
    template_id UUID REFERENCES templates(id),
    source_column VARCHAR(255),
    target_column VARCHAR(255),
    transformation VARCHAR(100),
    confidence_score FLOAT,
    ai_suggested BOOLEAN,
    user_edited BOOLEAN
);
```

### Learning Table (AI Improvement)
```sql
CREATE TABLE mapping_feedback (
    id UUID PRIMARY KEY,
    source_column VARCHAR(255),
    target_column VARCHAR(255),
    ai_suggested VARCHAR(255),
    user_corrected VARCHAR(255),
    context JSONB,  -- Schema, data types, samples
    created_at TIMESTAMP
);
```

---

## AI Integration Options

### Option A: Rule-Based AI (Lightweight)
```python
class RuleBasedMapper:
    """Simple pattern matching + fuzzy search."""
    
    RULES = {
        "email_patterns": r".*mail.*|.*email.*",
        "phone_patterns": r".*phone.*|.*tel.*|.*mobile.*",
        "name_patterns": r".*name.*|.*naam.*|.*nom.*"
    }
    
    def match(self, source_col, target_cols):
        # Fuzzy string matching (Levenshtein distance)
        # + pattern rules
        # + data type compatibility
```

**Pros:** Fast, no external dependencies, predictable
**Cons:** Limited learning, manual rule updates

### Option B: ML-Based AI (Advanced)
```python
class MLMapper:
    """Machine learning for mapping suggestions."""
    
    def __init__(self):
        self.model = load_pretrained_model("column_mapping_bert")
    
    def suggest(self, source_col, target_cols, samples):
        # Use pre-trained NLP model for semantic similarity
        # Train on user feedback (mapping_feedback table)
        # Improve over time
```

**Pros:** Learns from feedback, handles complex cases
**Cons:** Requires ML infrastructure, slower

### Option C: LLM Integration (Cloud)
```python
class LLMMapper:
    """Use GPT/Claude for mapping suggestions."""
    
    def suggest(self, source_schema, target_schema, sample_data):
        prompt = f"""
        Analyze these schemas and suggest column mappings:
        
        Source: {source_schema}
        Target: {target_schema}
        Sample data: {sample_data}
        
        Suggest mappings with confidence scores.
        """
        
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )
        
        return parse_suggestions(response)
```

**Pros:** Very smart, understands context, multi-language
**Cons:** API costs, latency, requires internet

---

## Implementation Roadmap

### Phase 1: Foundation (Week 1-2)
- [ ] Refactor `excel_analyzer.py` → `UniversalAnalyzer`
- [ ] Create `IntelligentMapper` with rule-based AI
- [ ] Build template editor UI (React)
- [ ] Multi-project database schema

### Phase 2: AI Mapping (Week 3-4)
- [ ] Fuzzy matching algorithm
- [ ] Data type compatibility checker
- [ ] Sample data comparison
- [ ] Confidence scoring system
- [ ] User feedback loop

### Phase 3: Template Library (Week 5-6)
- [ ] Transformation catalog
- [ ] Reusable template components
- [ ] Version control for templates
- [ ] Template marketplace (share between projects)

### Phase 4: Advanced Features (Week 7-8)
- [ ] ML model training (optional)
- [ ] LLM integration (optional)
- [ ] Auto-validation rules
- [ ] Collaboration features (multi-user)

---

## Example: New Project Setup

**Scenario:** Migrate from SAP to Salesforce

### Step 1: Create Project
```python
project = create_project(
    name="SAP to Salesforce Migration",
    source_system="SAP",
    target_system="Salesforce"
)
```

### Step 2: Upload Files
```python
upload_source(project, "SAP_Customers_Export.csv")
upload_target_template(project, "Salesforce_Accounts_Schema.json")
```

### Step 3: AI Analysis
```python
analysis = intelligent_mapper.analyze(
    source="SAP_Customers_Export.csv",
    target="Salesforce_Accounts_Schema.json"
)

# Output:
# {
#   "suggested_mappings": [
#     {"source": "KUNNR", "target": "AccountNumber", "confidence": 0.78},
#     {"source": "NAME1", "target": "Name", "confidence": 0.95},
#     ...
#   ],
#   "unmapped_source": ["ZZFIELD1", "ZZFIELD2"],
#   "unmapped_target": ["Industry", "Type"]
# }
```

### Step 4: Generate Template
```python
template = template_engine.generate(
    analysis=analysis,
    user_edits={
        "ZZFIELD1": "Custom_Field__c",
        "Industry": {"default": "Technology"}
    }
)

template_engine.save(template, "sap_to_salesforce_template.json")
```

### Step 5: Execute
```python
result = universal_etl.execute(
    template="sap_to_salesforce_template.json",
    source="SAP_Customers_Export.csv"
)

# Output: Salesforce_Accounts.csv (ready for import)
```

---

## Key Differentiators vs Manual ETL

| Feature | Manual ETL | Generic ETL Studio |
|---------|-----------|-------------------|
| Setup time | Days/weeks | Hours |
| AI mapping | No | Yes (80%+ accuracy) |
| Reusability | Low | High (template library) |
| Learning | No | Yes (improves over time) |
| Multi-project | Hard | Easy |
| Non-technical users | No | Yes (UI-driven) |
| Cost | High (developer time) | Low (one-time setup) |

---

## Storage Structure (Multi-Project)

```
data/
  projects/
    tata_vdp_telloport/
      sources/
        Gebruikers_*.xlsx
        Apparaten_*.xlsx
      targets/
        Tello_In_Users.xlsx
      templates/
        users_template.json
        equipment_template.json
      mappings/
        product_rename.json
        status_mapping.json
    
    sap_salesforce/
      sources/
        SAP_Customers.csv
      targets/
        Salesforce_Accounts.csv
      templates/
        customers_template.json
      mappings/
        country_codes.json
```

---

## Conclusion

**Recommendation:** **Hybrid Approach**

1. **Start with Rule-Based AI** (Phase 1-2)
   - Fast to implement
   - Works offline
   - Handles 80% of cases

2. **Add LLM for Complex Cases** (Phase 3-4)
   - User clicks "AI Assist" for tricky mappings
   - LLM analyzes context + samples
   - Provides smart suggestions

3. **Learn from User Feedback**
   - Every correction improves future suggestions
   - Build project-specific knowledge base
   - Share learnings across similar projects

**Key Success Factors:**
✅ **Template-driven** - All logic in editable JSON
✅ **AI-assisted** - Suggest, don't force
✅ **User-friendly** - Non-technical users can operate
✅ **Multi-tenant** - Isolated projects, shared infrastructure
✅ **Learning system** - Improves over time

This makes ETL Studio a **platform**, not just a TaTa tool! 🚀
