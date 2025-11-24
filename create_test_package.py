"""
Create minimal deployment package for server test
"""

import shutil
from pathlib import Path
from datetime import datetime

def create_test_package():
    """Create minimal test deployment package."""
    
    print("="*60)
    print("CREATING TEST DEPLOYMENT PACKAGE")
    print("="*60)
    
    # Create temp deploy directory
    deploy_dir = Path("deploy_test_minimal")
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    deploy_dir.mkdir()
    
    # Copy files
    files = [
        "test_deploy_app.py",
        "docs/TEST_DEPLOY.md"
    ]
    
    for file in files:
        src = Path(file)
        if src.exists():
            if src.parent != Path("."):
                dest_dir = deploy_dir / src.parent
                dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, deploy_dir / file)
            print(f"✓ Copied: {file}")
    
    # Create minimal requirements.txt
    requirements = deploy_dir / "requirements.txt"
    with open(requirements, 'w') as f:
        f.write("flask==3.0.0\n")
    print(f"✓ Created: requirements.txt")
    
    # Create README
    readme = deploy_dir / "README.txt"
    with open(readme, 'w', encoding='utf-8') as f:
        f.write("""ETL Studio - Test Deployment Package
========================================

This is a MINIMAL test package to verify:
1. Python works on server
2. Flask can run on port 5001
3. No conflict with existing application

INSTALLATION ON SERVER (37.97.190.49):
---------------------------------------

1. Upload this folder to server:
   /opt/etl_studio_test/

2. Setup Python environment:
   cd /opt/etl_studio_test
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

3. Test manually:
   python test_deploy_app.py
   
   # From another terminal:
   curl http://localhost:5001/api/health

4. Setup systemd service (see TEST_DEPLOY.md)

5. Verify from browser:
   http://37.97.190.49:5001

SUCCESS CRITERIA:
-----------------
✓ Service starts without errors
✓ Port 5001 accessible
✓ Existing app still runs (different port)
✓ Health endpoint returns JSON

After success → Deploy full ETL Studio
""")
    print(f"✓ Created: README.txt")
    
    # Create archive
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"etl_test_deploy_{timestamp}"
    shutil.make_archive(archive_name, 'zip', deploy_dir)
    
    print(f"\n{'='*60}")
    print(f"✅ TEST PACKAGE CREATED: {archive_name}.zip")
    print(f"{'='*60}")
    print(f"\nSize: {Path(archive_name + '.zip').stat().st_size / 1024:.1f} KB")
    print(f"\nNEXT STEPS:")
    print(f"1. Upload {archive_name}.zip to server 37.97.190.49")
    print(f"2. SSH to server")
    print(f"3. Follow instructions in README.txt")
    print(f"4. See docs/TEST_DEPLOY.md for detailed steps")
    
    # Cleanup
    shutil.rmtree(deploy_dir)
    
    return archive_name + '.zip'

if __name__ == "__main__":
    create_test_package()
