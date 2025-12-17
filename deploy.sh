#!/bin/bash
set -e

echo "🚀 Deploying Spot Watcher Lambda to Mumbai (ap-south-1)"
echo "================================================"

# Build TypeScript
echo "📦 Building TypeScript..."
npm run build

# Deploy with CDK
echo "🚀 Deploying stack..."
npx cdk deploy --require-approval never

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📊 Stack Info:"
aws cloudformation describe-stacks --stack-name SpotWatcherStack --region ap-south-1 --query 'Stacks[0].Outputs' --output table

echo ""
echo "📝 To view logs:"
echo "aws logs tail /aws/lambda/SpotWatcherStack-SpotWatcherFunction --follow --region ap-south-1"
