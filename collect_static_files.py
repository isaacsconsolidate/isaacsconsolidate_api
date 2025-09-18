import os
import shutil
from pathlib import Path

def setup_static_files():
    # Define paths
    base_dir = Path(__file__).resolve().parent
    static_dir = base_dir / 'static'
    staticfiles_dir = base_dir / 'staticfiles'
    admin_js_src = Path(os.path.dirname(os.path.abspath(__file__))) / 'venv' / 'lib' / 'python3.10' / 'site-packages' / 'django' / 'contrib' / 'admin' / 'static' / 'admin'
    rest_framework_js_src = Path(os.path.dirname(os.path.abspath(__file__))) / 'venv' / 'lib' / 'python3.10' / 'site-packages' / 'rest_framework' / 'static' / 'rest_framework'
    
    print(f"Base directory: {base_dir}")
    print(f"Static directory: {static_dir}")
    print(f"Static files directory: {staticfiles_dir}")
    print(f"Admin JS source: {admin_js_src}")
    print(f"REST Framework source: {rest_framework_js_src}")
    
    # Create necessary directories
    os.makedirs(static_dir, exist_ok=True)
    os.makedirs(staticfiles_dir, exist_ok=True)
    
    # Copy admin static files
    if admin_js_src.exists():
        admin_dest = static_dir / 'admin'
        if admin_dest.exists():
            shutil.rmtree(admin_dest)
        shutil.copytree(admin_js_src, admin_dest)
        print(f"Copied admin static files to {admin_dest}")
    else:
        print(f"Warning: Admin static files not found at {admin_js_src}")
    
    # Copy REST framework static files
    if rest_framework_js_src.exists():
        rest_framework_dest = static_dir / 'rest_framework'
        if rest_framework_dest.exists():
            shutil.rmtree(rest_framework_dest)
        shutil.copytree(rest_framework_js_src, rest_framework_dest)
        print(f"Copied REST framework static files to {rest_framework_dest}")
    else:
        print(f"Warning: REST framework static files not found at {rest_framework_js_src}")
    
    # Run collectstatic
    print("\nRunning collectstatic...")
    os.system('python manage.py collectstatic --noinput')
    
    print("\nStatic files setup complete!")

if __name__ == "__main__":
    setup_static_files()
