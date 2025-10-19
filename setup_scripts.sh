#!/bin/bash
echo "=== Setting Up All Scripts ==="

echo "Making all scripts executable..."
chmod +x *.sh

echo "Checking script permissions..."
ls -la *.sh

echo "Testing script execution..."
for script in *.sh; do
    if [ -f "$script" ] && [ -x "$script" ]; then
        echo "✅ $script is executable"
    else
        echo "❌ $script is not executable"
        chmod +x "$script"
        echo "   Fixed: $script is now executable"
    fi
done

echo -e "\n=== Script Setup Complete ==="
echo "All scripts are now executable and ready to use"
echo "Available scripts:"
ls -la *.sh | awk '{print "  " $9 " - " $1}'
