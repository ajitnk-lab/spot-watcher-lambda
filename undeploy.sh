#!/bin/bash
set -e

echo "🗑️  Undeploying Spot Watcher Lambda from Mumbai"
echo "================================================"

npx cdk destroy --force

echo ""
echo "✅ Spot Watcher Lambda removed successfully!"
