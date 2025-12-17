# Quick Start Guide

## Deploy Watcher Lambda (One-time setup)

```bash
cd spot-watcher-lambda
npm install
./deploy.sh
```

That's it! The Lambda will now monitor all spot instances with `AutoShutdown=enabled` tag.

## Undeploy

```bash
./undeploy.sh
```

## How to Use with Spot Instances

The Mumbai spot deployment template has been updated to automatically add the `AutoShutdown=enabled` tag.

Just deploy your spot instances normally:
```bash
cd ..
./deploy-mumbai-v2.sh
```

The watcher Lambda will:
1. Check every 30 minutes
2. Monitor CPU usage for last 60 minutes
3. Delete stack if CPU < 5% for 60 minutes

## Verify It's Working

Check Lambda logs:
```bash
aws logs tail /aws/lambda/SpotWatcherStack-SpotWatcherFunction --follow --region ap-south-1
```

Manually trigger a check:
```bash
aws lambda invoke --function-name SpotWatcherStack-SpotWatcherFunction --region ap-south-1 output.json
cat output.json
```

## Cost

~$0.0003/month (basically free)
