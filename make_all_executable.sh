#!/bin/bash
echo "=== Making All Scripts Executable ==="

echo "Making all .sh files executable..."
chmod +x *.sh

echo "Checking permissions..."
ls -la *.sh

echo "Testing execution..."
for script in *.sh; do
    if [ -f "$script" ] && [ -x "$script" ]; then
        echo "✅ $script is executable"
    else
        echo "❌ $script is not executable"
    fi
done

echo -e "\n=== All Scripts Made Executable ==="
echo "Total scripts: $(ls *.sh | wc -l)"
echo "Executable scripts: $(ls -la *.sh | grep -c "^-rwx")"
