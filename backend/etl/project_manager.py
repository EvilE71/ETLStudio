"""
Project Manager - Multi-client ETL project management
Each client gets isolated project with own sources, templates, outputs
"""

import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List

class ProjectManager:
    """Manage ETL projects for multiple clients."""
    
    def __init__(self, base_dir: Path = Path("data/projects")):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
    
    def create_project(
        self,
        name: str,
        client: str,
        description: str,
        source_system: str,
        target_system: str,
        created_by: str = "ETL Studio"
    ) -> Dict[str, Any]:
        """
        Create new ETL project.
        
        Args:
            name: Project name (e.g., "TaTa VDP to TelloPort")
            client: Client identifier (e.g., "tata")
            description: Project description
            source_system: Source system name (e.g., "VDP")
            target_system: Target system name (e.g., "TelloPort")
            created_by: User who created project
            
        Returns:
            Project metadata
        """
        project_id = str(uuid.uuid4())
        project_slug = f"{client}_{source_system}_{target_system}".lower().replace(" ", "_")
        
        project_dir = self.base_dir / project_slug
        
        # Create project directory structure
        (project_dir / "sources").mkdir(parents=True, exist_ok=True)
        (project_dir / "targets").mkdir(parents=True, exist_ok=True)
        (project_dir / "templates").mkdir(parents=True, exist_ok=True)
        (project_dir / "mappings").mkdir(parents=True, exist_ok=True)
        (project_dir / "outputs").mkdir(parents=True, exist_ok=True)
        (project_dir / "validations").mkdir(parents=True, exist_ok=True)
        
        # Create project metadata
        project_metadata = {
            "id": project_id,
            "name": name,
            "slug": project_slug,
            "client": client,
            "description": description,
            "source_system": source_system,
            "target_system": target_system,
            "created_at": datetime.now().isoformat(),
            "created_by": created_by,
            "status": "active",
            "pipelines": [],
            "folder_structure": {
                "sources": "Uploaded source files (VDP exports, CSV, etc)",
                "targets": "Target schema templates",
                "templates": "ETL pipeline templates (JSON)",
                "mappings": "Column mappings and business logic (JSON)",
                "outputs": "Generated output files (Tello_In_*)",
                "validations": "Data quality validation sessions"
            }
        }
        
        # Save metadata
        metadata_file = project_dir / "project.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(project_metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Created project: {name}")
        print(f"  ID: {project_id}")
        print(f"  Path: {project_dir}")
        
        return project_metadata
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """List all projects."""
        projects = []
        
        for project_dir in self.base_dir.iterdir():
            if project_dir.is_dir():
                metadata_file = project_dir / "project.json"
                if metadata_file.exists():
                    with open(metadata_file, 'r', encoding='utf-8') as f:
                        projects.append(json.load(f))
        
        return sorted(projects, key=lambda p: p['created_at'], reverse=True)
    
    def get_project(self, project_slug: str) -> Optional[Dict[str, Any]]:
        """Get project metadata by slug."""
        project_dir = self.base_dir / project_slug
        metadata_file = project_dir / "project.json"
        
        if metadata_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return None
    
    def add_pipeline(
        self,
        project_slug: str,
        pipeline_name: str,
        description: str,
        timing: str = "staging"
    ) -> Dict[str, Any]:
        """
        Add pipeline to project.
        
        Args:
            project_slug: Project identifier
            pipeline_name: Pipeline name (e.g., "users", "products")
            description: Pipeline description
            timing: "staging" or "cutover"
        """
        project = self.get_project(project_slug)
        if not project:
            raise ValueError(f"Project not found: {project_slug}")
        
        pipeline = {
            "name": pipeline_name,
            "description": description,
            "timing": timing,
            "status": "draft",
            "created_at": datetime.now().isoformat(),
            "template_file": f"templates/{pipeline_name}_template.json",
            "mapping_file": f"mappings/column_mapping_{pipeline_name}.json"
        }
        
        project['pipelines'].append(pipeline)
        
        # Save updated metadata
        project_dir = self.base_dir / project_slug
        metadata_file = project_dir / "project.json"
        
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(project, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Added pipeline '{pipeline_name}' to project '{project['name']}'")
        
        return pipeline
    
    def upload_source(
        self,
        project_slug: str,
        source_file: Path,
        description: str = ""
    ):
        """Upload source file to project."""
        import shutil
        
        project_dir = self.base_dir / project_slug
        sources_dir = project_dir / "sources"
        
        if not project_dir.exists():
            raise ValueError(f"Project not found: {project_slug}")
        
        # Copy file to sources
        dest_file = sources_dir / source_file.name
        shutil.copy2(source_file, dest_file)
        
        print(f"✓ Uploaded source: {source_file.name}")
        print(f"  Destination: {dest_file}")
        
        return dest_file
    
    def create_target_template(
        self,
        project_slug: str,
        pipeline_name: str,
        columns: List[str],
        required_columns: List[str] = None
    ):
        """Create target schema template."""
        project_dir = self.base_dir / project_slug
        targets_dir = project_dir / "targets"
        
        template = {
            "pipeline": pipeline_name,
            "target_file": f"Tello_In_{pipeline_name.title()}.xlsx",
            "columns": columns,
            "required_columns": required_columns or [],
            "created_at": datetime.now().isoformat()
        }
        
        template_file = targets_dir / f"{pipeline_name}_target_schema.json"
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Created target template: {pipeline_name}")
        
        return template
    
    def get_project_stats(self, project_slug: str) -> Dict[str, Any]:
        """Get project statistics."""
        project_dir = self.base_dir / project_slug
        
        if not project_dir.exists():
            return {}
        
        stats = {
            "sources": len(list((project_dir / "sources").glob("*"))),
            "templates": len(list((project_dir / "templates").glob("*.json"))),
            "mappings": len(list((project_dir / "mappings").glob("*.json"))),
            "outputs": len(list((project_dir / "outputs").glob("*.xlsx"))),
            "validations": len(list((project_dir / "validations").glob("*.json")))
        }
        
        return stats
