"""
Setup TaTa Project
Initialize TaTa VDP → TelloPort migration project
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from etl.project_manager import ProjectManager

def setup_tata_project():
    """Setup TaTa project with all pipelines."""
    
    print("="*80)
    print("TATA PROJECT SETUP")
    print("="*80)
    
    pm = ProjectManager()
    
    # Create TaTa project
    project = pm.create_project(
        name="TaTa Steel VDP to TelloPort Migration",
        client="tata",
        description="Multi-pipeline ETL for TaTa Steel: Users, Products, Equipment, Stock, Vending Config",
        source_system="VDP",
        target_system="TelloPort",
        created_by="Erwin"
    )
    
    print("\n" + "="*80)
    print("ADDING PIPELINES")
    print("="*80)
    
    # Add pipelines
    pipelines = [
        {
            "name": "users",
            "description": "User master data: Gebruikers → Tello_In_Users",
            "timing": "staging"
        },
        {
            "name": "products",
            "description": "Product catalog: Catalogus → Tello_In_Products",
            "timing": "staging"
        },
        {
            "name": "product_groups",
            "description": "Product categories: Productgroepen → Tello_In_ProductGroups",
            "timing": "staging"
        },
        {
            "name": "vending_config",
            "description": "Vending machine configuration: Oude Tabel → Tello_In_Spot_Slot",
            "timing": "staging"
        },
        {
            "name": "questionnaires",
            "description": "Equipment questionnaires",
            "timing": "staging"
        },
        {
            "name": "equipment",
            "description": "Equipment with current status: Apparaten → Tello_In_Equipment",
            "timing": "cutover"
        },
        {
            "name": "stock",
            "description": "Current stock levels: Voorraad → Tello_In_Stock",
            "timing": "cutover"
        }
    ]
    
    for pipeline_config in pipelines:
        pm.add_pipeline(
            project_slug=project['slug'],
            pipeline_name=pipeline_config['name'],
            description=pipeline_config['description'],
            timing=pipeline_config['timing']
        )
    
    print("\n" + "="*80)
    print("UPLOADING SOURCE FILES")
    print("="*80)
    
    # Upload VDP files
    vdp_files = [
        "VDPFiles/tata/Gebruikers_23-11-2025-165055.xlsx",
        "VDPFiles/tata/ProducteninTatasteelcatalogusfragment_23-11-2025-163510.xlsx",
        "VDPFiles/tata/Eigenproductgroepen_23-11-2025-163559.xlsx",
        "VDPFiles/tata/Apparaten_23-11-2025-163630.xlsx",
        "VDPFiles/tata/Vendingvoorraadoverzicht_23-11-2025-163720.xlsx",
        "VDPFiles/tata/Mogelijkeunittypes_23-11-2025-164101.xlsx",
        "VDPFiles/tata/Machine_Unit_Oude_Tabel_TAT_V2.xlsx"
    ]
    
    for vdp_file in vdp_files:
        source_path = Path(vdp_file)
        if source_path.exists():
            pm.upload_source(
                project_slug=project['slug'],
                source_file=source_path,
                description=f"VDP export: {source_path.stem}"
            )
    
    print("\n" + "="*80)
    print("CREATING TARGET TEMPLATES")
    print("="*80)
    
    # Create target templates
    pm.create_target_template(
        project_slug=project['slug'],
        pipeline_name="users",
        columns=["user_identifier", "user_name", "user_badge", "user_email", "user_phone", "user_active"],
        required_columns=["user_badge", "user_name"]
    )
    
    pm.create_target_template(
        project_slug=project['slug'],
        pipeline_name="products",
        columns=["product_ean", "product_sku", "product_type", "product_name", "product_category_name"],
        required_columns=["product_ean", "product_sku"]
    )
    
    print("\n" + "="*80)
    print("PROJECT SUMMARY")
    print("="*80)
    
    stats = pm.get_project_stats(project['slug'])
    
    print(f"\nProject: {project['name']}")
    print(f"ID: {project['id']}")
    print(f"Path: data/projects/{project['slug']}")
    print(f"\nPipelines: {len(project['pipelines'])}")
    print(f"  - STAGING: {sum(1 for p in project['pipelines'] if p['timing'] == 'staging')}")
    print(f"  - CUTOVER: {sum(1 for p in project['pipelines'] if p['timing'] == 'cutover')}")
    print(f"\nFiles:")
    print(f"  - Sources: {stats['sources']}")
    print(f"  - Templates: {stats['templates']}")
    print(f"  - Target schemas: 2")
    
    print("\n✅ TaTa project setup complete!")
    print(f"\nNext steps:")
    print(f"1. Review project structure: data/projects/{project['slug']}/")
    print(f"2. Create column mappings for each pipeline")
    print(f"3. Test transformations")
    print(f"4. Execute pipelines (STAGING first, then CUTOVER)")

if __name__ == "__main__":
    setup_tata_project()
