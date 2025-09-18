#!/bin/bash

# Enable debug mode
set -x

# Set paths
VENV_PATH="/home/professor/Desktop/isaacconsolidate/venv"
PROJECT_PATH="/home/professor/Desktop/isaacconsolidate/isaacsconsolidated_api"
STATIC_PATH="${PROJECT_PATH}/static"
STATICFILES_PATH="${PROJECT_PATH}/staticfiles"

# Create necessary directories with verbose output
echo "Creating static directories..."
mkdir -vp "${STATIC_PATH}/admin"
mkdir -vp "${STATIC_PATH}/rest_framework"

# Function to copy files with error handling
copy_with_checks() {
    local src=$1
    local dest=$2
    
    if [ -d "$src" ]; then
        echo "Copying from $src to $dest"
        cp -vr "$src"/* "$dest"/ 2>/dev/null || echo "Warning: Could not copy from $src"
    else
        echo "Source directory does not exist: $src"
    fi
}

# Copy admin static files
echo "Copying admin static files..."
copy_with_checks "${VENV_PATH}/lib/python3.12/site-packages/django/contrib/admin/static/admin" "${STATIC_PATH}/admin"

# Copy REST framework static files
echo "Copying REST framework static files..."
copy_with_checks "${VENV_PATH}/lib/python3.12/site-packages/rest_framework/static/rest_framework" "${STATIC_PATH}/rest_framework"

# Set proper permissions
echo "Setting permissions..."
find "${STATIC_PATH}" -type d -exec chmod 755 {} \;
find "${STATIC_PATH}" -type f -exec chmod 644 {} \;

# Run collectstatic with debug info
echo "Running collectstatic..."
export DJANGO_DEBUG=True
python3 manage.py collectstatic --noinput --clear --verbosity 3

# Check if static files were created
if [ -d "${STATICFILES_PATH}" ]; then
    echo -e "\nStatic files have been collected to: ${STATICFILES_PATH}"
    echo -e "Directory contents (first 10 items):"
    find "${STATICFILES_PATH}" -type f | head -n 10
else
    echo -e "\nError: Static files were not collected. Check the output above for errors."
    exit 1
fi

echo -e "\nStatic files setup complete!"
echo -e "You can now access static files at: http://localhost:8000/static/"
