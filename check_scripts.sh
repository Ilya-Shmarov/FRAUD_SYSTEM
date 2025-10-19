#!/bin/bash
echo "=== Checking All Scripts ==="

scripts=("quick_start.sh" "restart.sh" "clean.sh" "status.sh" "health_check.sh" "setup_all.sh" "demo.sh" "stop.sh")

for script in "${scripts[@]}"; do
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            echo "✅ $script is executable"
        else
            echo "❌ $script is not executable"
            chmod +x "$script"
            echo "   Fixed: $script is now executable"
        fi
    else
        echo "❌ $script is missing"
    fi
done

echo -e "\n=== Script Check Complete ==="
