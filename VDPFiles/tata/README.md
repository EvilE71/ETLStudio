# TaTa Client - VDP Files

Plaats hier de **ruwe VDP/OctoParse exports** voor TaTa Steel.

## Verwachte Bestanden

Na eerste scan worden de verwachte bestanden geregistreerd in:
`data/clients/tata/vdp_file_inventory.json`

## Upload Instructies

1. Download exports van VDP systeem
2. Download OctoParse scraping resultaten
3. Plaats alle bestanden in deze folder
4. Run: `python scan_vdp_files.py --client tata`
5. ETL Studio registreert de structuur

## Validatie

Bij elke ETL run controleert het systeem:
- ✓ Alle bestanden aanwezig?
- ✓ Structuur ongewijzigd (sheets, kolommen)?
- ✓ Recente data (modified timestamp)?

**Wijzigingen in VDP export structuur?**
Re-run de scanner om inventory bij te werken.
