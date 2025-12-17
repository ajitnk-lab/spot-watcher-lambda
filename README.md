# Spot Instance Watcher Lambda

Automated monitoring and deletion of idle spot instances in Mumbai (ap-south-1).

## Features

- ✅ Runs every 30 minutes via EventBridge
- ✅ Monitors instances tagged with `AutoShutdown=enabled`
- ✅ Checks CPU utilization for last 60 minutes
- ✅ Deletes CloudFormation stack if CPU < 5% for 60 minutes
- ✅ Independent of spot instances (survives instance termination)
- ✅ Cost: ~$0.0003/month (negligible)

## Prerequisites

- AWS CDK installed: `npm install -g aws-cdk`
- AWS credentials configured
- Node.js 18+

## Deploy

```bash
cd spot-watcher-lambda
npm install
npm run deploy
```

## Undeploy

```bash
npm run destroy
```

## How It Works

1. EventBridge triggers Lambda every 30 minutes
2. Lambda finds all running EC2 instances with tag `AutoShutdown=enabled`
3. For each instance:
   - Gets CloudFormation stack name from instance tags
   - Queries CloudWatch for CPU metrics (last 60 minutes)
   - If average CPU < 5% for 60 minutes → deletes the stack
4. Lambda logs all actions to CloudWatch Logs

## Configuration

Edit `lambda/index.py` to adjust:
- `IDLE_THRESHOLD_MINUTES = 60` - How long to wait before deletion
- `CPU_THRESHOLD = 5.0` - CPU percentage threshold

Edit `lib/spot-watcher-stack.ts` to adjust:
- `schedule: events.Schedule.rate(cdk.Duration.minutes(30))` - Check frequency

## Required Instance Tags

Your spot instances MUST have these tags:
- `AutoShutdown=enabled` - Enables monitoring
- `aws:cloudformation:stack-name=<stack-name>` - Auto-added by CloudFormation

## Testing

Manually invoke the Lambda:
```bash
aws lambda invoke --function-name SpotWatcherStack-SpotWatcherFunction --region ap-south-1 output.json
cat output.json
```

Check logs:
```bash
aws logs tail /aws/lambda/SpotWatcherStack-SpotWatcherFunction --follow --region ap-south-1
```

## Cost Breakdown

- Lambda invocations: 2/hour × 720 hours = 1,440/month = $0.0003
- Lambda execution: ~100ms × 1,440 = negligible
- CloudWatch metrics: Free (basic monitoring)
- **Total: < $0.01/month**
