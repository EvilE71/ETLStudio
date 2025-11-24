"""
Quick Deploy Script - Test local, deploy to production
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """Run shell command and check result."""
    print(f"\n{'='*60}")
    print(f"▶ {description}")
    print(f"{'='*60}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} - SUCCESS")
        if result.stdout:
            print(result.stdout)
    else:
        print(f"❌ {description} - FAILED")
        if result.stderr:
            print(result.stderr)
        return False
    
    return True

def test_local():
    """Test local environment."""
    print("\n" + "="*60)
    print("LOCAL TESTING")
    print("="*60)
    
    # Check Python
    if not run_command("python --version", "Check Python version"):
        return False
    
    # Check dependencies
    if not run_command("pip list | findstr pandas", "Check pandas installed"):
        print("⚠️  Installing dependencies...")
        run_command("pip install -r backend/requirements.txt", "Install dependencies")
    
    # Test imports
    test_import = """
python -c "
import sys
sys.path.insert(0, 'backend')
from etl.project_manager import ProjectManager
from etl.excel_analyzer import ExcelAnalyzer
print('✅ All imports successful')
"
"""
    if not run_command(test_import, "Test Python imports"):
        return False
    
    # Test Flask health endpoint (if running)
    print("\n📝 To test Flask app, run in separate terminal:")
    print("   python backend/main.py")
    print("   Then visit: http://localhost:5001/api/health")
    
    return True

def create_deployment_package():
    """Create deployment package (exclude dev files)."""
    print("\n" + "="*60)
    print("CREATE DEPLOYMENT PACKAGE")
    print("="*60)
    
    import shutil
    import tempfile
    from datetime import datetime
    
    # Create temp directory
    temp_dir = Path(tempfile.mkdtemp())
    deploy_dir = temp_dir / "ETLStudio"
    
    print(f"📦 Creating package in: {deploy_dir}")
    
    # Copy essential files
    files_to_copy = [
        "backend/",
        "data/projects/tata_vdp_telloport/mappings/",
        "data/projects/tata_vdp_telloport/targets/",
        "data/projects/tata_vdp_telloport/project.json",
        "docs/",
        ".gitignore"
    ]
    
    for item in files_to_copy:
        src = Path(item)
        if src.exists():
            if src.is_dir():
                dest = deploy_dir / item
                shutil.copytree(src, dest, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
                print(f"  ✓ Copied directory: {item}")
            else:
                dest = deploy_dir / item
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                print(f"  ✓ Copied file: {item}")
    
    # Create archive
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"etl_studio_deploy_{timestamp}"
    archive_path = Path(f"{archive_name}.zip")
    
    shutil.make_archive(archive_name, 'zip', temp_dir)
    
    print(f"\n✅ Deployment package created: {archive_path}")
    print(f"\n📤 Upload this file to server 37.97.190.49")
    print(f"   Then unzip and run setup on server")
    
    return True

def show_deployment_steps():
    """Show manual deployment steps."""
    print("\n" + "="*60)
    print("DEPLOYMENT STEPS TO PRODUCTION")
    print("="*60)
    
    print("""
1. OPTION A: Git Deploy (Recommended)
   -----------------------------------
   LOCAL:
     git add .
     git commit -m "Update ETL Studio"
     git push origin main
   
   SERVER (SSH to 37.97.190.49):
     cd /path/to/ETLStudio
     git pull
     systemctl restart etl-studio

2. OPTION B: Manual Deploy (Simple)
   ---------------------------------
   1. Run: python quick_deploy.py
   2. Upload generated .zip to server via SFTP
   3. SSH to server:
      cd /path/to/ETLStudio
      unzip etl_studio_deploy_*.zip
      systemctl restart etl-studio

3. OPTION C: rsync (Efficient)
   ---------------------------
   rsync -avz --exclude 'venv' --exclude '__pycache__' \\
     C:\\ETLStudio\\ user@37.97.190.49:/path/to/ETLStudio/

4. Verify Deployment
   -----------------
   curl http://37.97.190.49:5001/api/health
   
   Expected: {"status": "ok", ...}
""")

def main():
    """Main deployment workflow."""
    print("""
╔══════════════════════════════════════════════════════════╗
║           ETL STUDIO - QUICK DEPLOY TOOL                 ║
╚══════════════════════════════════════════════════════════╝
""")
    
    # Test local
    if not test_local():
        print("\n❌ Local testing failed. Fix errors before deploying.")
        sys.exit(1)
    
    print("\n✅ Local tests passed!")
    
    # Ask user what to do
    print("\nWhat would you like to do?")
    print("1. Create deployment package (.zip)")
    print("2. Show deployment steps")
    print("3. Both")
    print("0. Exit")
    
    choice = input("\nChoice (0-3): ").strip()
    
    if choice == "1":
        create_deployment_package()
    elif choice == "2":
        show_deployment_steps()
    elif choice == "3":
        create_deployment_package()
        show_deployment_steps()
    else:
        print("\n👋 Exiting...")
        sys.exit(0)
    
    print("\n" + "="*60)
    print("✅ DEPLOYMENT PREPARATION COMPLETE")
    print("="*60)
    print("\nSee docs/DEPLOYMENT.md for detailed instructions")

if __name__ == "__main__":
    main()
