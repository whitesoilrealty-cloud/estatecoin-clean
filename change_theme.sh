#!/bin/bash

echo "=========================================="
echo "  ESTATECOIN THEME CHANGER"
echo "=========================================="
echo ""
echo "Current Theme: Orange"
echo ""
echo "Choose New Theme:"
echo "1. Blue"
echo "2. Green"
echo "3. Purple"
echo "4. Red"
echo "5. Custom (enter color name)"
echo ""
read -p "Enter choice (1-5): " choice

case $choice in
    1)
        NEW_COLOR="blue"
        ;;
    2)
        NEW_COLOR="green"
        ;;
    3)
        NEW_COLOR="purple"
        ;;
    4)
        NEW_COLOR="red"
        ;;
    5)
        read -p "Enter color name (e.g., teal, indigo): " NEW_COLOR
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "Changing theme from Orange to $NEW_COLOR..."
echo ""

cd /app/frontend/src

# Backup first
echo "Creating backup..."
tar -czf /app/frontend/src_backup_$(date +%Y%m%d_%H%M%S).tar.gz .

# Replace colors
echo "Replacing colors..."
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-50/$NEW_COLOR-50/g" {} +
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-100/$NEW_COLOR-100/g" {} +
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-200/$NEW_COLOR-200/g" {} +
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-300/$NEW_COLOR-300/g" {} +
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-500/$NEW_COLOR-500/g" {} +
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-600/$NEW_COLOR-600/g" {} +
find . -type f \( -name "*.jsx" -o -name "*.js" -o -name "*.css" \) -exec sed -i "s/orange-700/$NEW_COLOR-700/g" {} +

echo ""
echo "=========================================="
echo "✅ THEME CHANGED SUCCESSFULLY!"
echo "=========================================="
echo ""
echo "Theme changed to: $NEW_COLOR"
echo "Backup saved in: /app/frontend/"
echo ""
echo "Frontend will auto-reload in a few seconds..."
echo "Visit: http://localhost:3000"
echo ""
