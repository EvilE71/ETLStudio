# VDPFiles Directory

Deze map bevat de **ruwe input bestanden** zoals je ze ontvangt van VDP/OctoParse.

## 📁 Structuur: Per Client

```
VDPFiles/
  tata/              ← TaTa Steel client
    *.xlsx           Ruwe VDP exports
  klant2/            ← Andere klant
    *.xlsx
  klant3/
    ...
```

### ✅ Voordelen Multi-Client Structuur:
- **Gescheiden data** per klant (geen conflicten)
- **Zelfde bestandsnamen** mogelijk voor verschillende klanten
- **Client-specifieke configuratie** in `data/clients/<client>/`
- **Makkelijk schaalbaar** naar nieuwe klanten

## 🔄 Workflow per Client

### 1. Nieuwe Client Toevoegen:
```powershell
# Maak client folder
mkdir VDPFiles\nieuwe_klant

# Plaats VDP exports
# Run scanner
python scan_vdp_files.py --client nieuwe_klant
```

### 2. VDP Files Uploaden:
- Plaats bestanden in `VDPFiles/<client>/`
- Behoud originele bestandsnamen
- ETL Studio detecteert automatisch structuur

### 3. Validatie:
- Bij elke run controleert ETL Studio:
  - ✓ Alle verwachte files aanwezig?
  - ✓ Structuur ongewijzigd?
  - ✓ Client configuratie compleet?

**Zie `data/clients/<client>/vdp_file_inventory.json` voor verwachte files.**
