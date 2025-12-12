#!/bin/bash

# Quick Migration Script for MongoDB Atlas
# This script guides you through the migration process step by step

echo "================================================================================"
echo "           MongoDB Atlas Migration - Quick Start Guide"
echo "================================================================================"
echo ""
echo "This script will help you migrate your EstateCoin database to MongoDB Atlas"
echo ""
echo "⚠️  IMPORTANT: Before running this script, you need:"
echo "    1. MongoDB Atlas account (free tier available)"
echo "    2. MongoDB Atlas connection string"
echo ""
echo "If you don't have these yet, follow the guide at:"
echo "    /app/MIGRATION_GUIDE.md"
echo ""
echo "================================================================================"
echo ""

# Check if backup file exists
if [ ! -f "/app/mongodb_backup.json" ]; then
    echo "❌ Error: Backup file not found at /app/mongodb_backup.json"
    echo "   Please run the export script first."
    exit 1
fi

echo "✅ Backup file found ($(du -h /app/mongodb_backup.json | cut -f1))"
echo ""

# Ask user if they have MongoDB Atlas connection string
read -p "Do you have your MongoDB Atlas connection string ready? (yes/no): " has_connection

if [ "$has_connection" != "yes" ] && [ "$has_connection" != "y" ]; then
    echo ""
    echo "Please set up MongoDB Atlas first:"
    echo ""
    echo "1. Go to: https://www.mongodb.com/cloud/atlas/register"
    echo "2. Create a free M0 cluster"
    echo "3. Create a database user"
    echo "4. Whitelist IP: 0.0.0.0/0"
    echo "5. Get connection string"
    echo ""
    echo "Then run this script again!"
    exit 0
fi

echo ""
echo "Great! Let's update your configuration..."
echo ""

# Prompt for connection string
read -p "Enter your MongoDB Atlas connection string: " mongo_url

if [ -z "$mongo_url" ]; then
    echo "❌ Error: Connection string cannot be empty"
    exit 1
fi

# Backup current .env
echo ""
echo "📦 Backing up current .env file..."
cp /app/backend/.env /app/backend/.env.backup
echo "✅ Backup saved to /app/backend/.env.backup"

# Update MONGO_URL in .env
echo ""
echo "🔧 Updating MongoDB connection string..."

# Read current .env and update MONGO_URL
temp_file=$(mktemp)
while IFS= read -r line; do
    if [[ $line == MONGO_URL=* ]]; then
        echo "MONGO_URL=\"$mongo_url\""
    else
        echo "$line"
    fi
done < /app/backend/.env > "$temp_file"

mv "$temp_file" /app/backend/.env

echo "✅ Configuration updated"
echo ""

# Ask if user wants to import data now
read -p "Do you want to import the backup data now? (yes/no): " import_now

if [ "$import_now" == "yes" ] || [ "$import_now" == "y" ]; then
    echo ""
    echo "📤 Starting data import..."
    echo "================================================================================"
    
    cd /app
    python3 import_mongodb_backup.py
    
    import_status=$?
    
    echo "================================================================================"
    
    if [ $import_status -eq 0 ]; then
        echo ""
        echo "✅ Data import completed successfully!"
        echo ""
        echo "🔄 Restarting services..."
        sudo supervisorctl restart backend
        sudo supervisorctl restart frontend
        
        echo ""
        echo "================================================================================"
        echo "                    ✅ MIGRATION COMPLETE!"
        echo "================================================================================"
        echo ""
        echo "Next steps:"
        echo "  1. Log into your application"
        echo "  2. Verify transaction history shows all records"
        echo "  3. Check that user balances are correct"
        echo "  4. Test deposit/withdrawal functionality"
        echo ""
        echo "If everything works correctly:"
        echo "  - Your data is now persistent across deployments"
        echo "  - You can safely delete the backup file"
        echo ""
        echo "Backup files location:"
        echo "  - /app/mongodb_backup.json"
        echo "  - /app/backend/.env.backup"
        echo ""
        echo "================================================================================"
    else
        echo ""
        echo "❌ Data import failed!"
        echo ""
        echo "Restoring previous configuration..."
        cp /app/backend/.env.backup /app/backend/.env
        echo "✅ Configuration restored"
        echo ""
        echo "Please check:"
        echo "  1. MongoDB Atlas connection string is correct"
        echo "  2. Database user has proper permissions"
        echo "  3. IP whitelist includes 0.0.0.0/0"
        echo ""
        echo "For help, see: /app/MIGRATION_GUIDE.md"
    fi
else
    echo ""
    echo "Configuration updated but data not imported."
    echo ""
    echo "To import data later, run:"
    echo "  cd /app"
    echo "  python3 import_mongodb_backup.py"
    echo ""
fi
