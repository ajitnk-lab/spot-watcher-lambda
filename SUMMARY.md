# Spot Watcher Lambda - Implementation Summary

## What Was Created

### 1. CDK Project Structure
```
spot-watcher-lambda/
├── lambda/index.py          # Lambda function code
├── lib/spot-watcher-stack.ts # CDK stack definition
├── bin/app.ts               # CDK app entry point
├── deploy.sh                # One-command deployment
├── undeploy.sh              # One-command removal
└── README.md                # Full documentation
```

### 2. Lambda Function (`lambda/index.py`)
- **Trigger**: EventBridge every 30 minutes
- **Logic**:
  1. Find all EC2 instances with tag `AutoShutdown=enabled`
  2. Get CloudFormation stack name from instance tags
  3. Query CloudWatch for CPU metrics (last 60 minutes)
  4. If avg CPU < 5% for 60 min → delete stack
- **Permissions**: EC2 describe, CloudWatch metrics, CloudFormation delete

### 3. Infrastructure (`lib/spot-watcher-stack.ts`)
- Lambda function (Python 3.11, 256MB, 60s timeout)
- EventBridge rule (every 30 minutes)
- IAM role with required permissions
- CloudWatch Logs for monitoring

### 4. Updated Mumbai Template
- Added `AutoShutdown=enabled` tag to all instance types
- Instances will be automatically monitored by Lambda

## How It Works

```
┌─────────────────┐
│  EventBridge    │  Triggers every 30 min
│  (Cron Rule)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Lambda         │  1. Find instances with AutoShutdown=enabled
│  Function       │  2. Check CPU metrics (60 min)
└────────┬────────┘  3. Delete stack if idle
         │
         ├──────────► EC2 API (find instances)
         ├──────────► CloudWatch API (get metrics)
         └──────────► CloudFormation API (delete stack)
```

## Advantages Over Previous Approach

| Previous (On-Instance Cron) | New (External Lambda) |
|------------------------------|----------------------|
| ❌ Lost IAM permissions on termination | ✅ Independent IAM role |
| ❌ Partial stack deletion failures | ✅ Clean deletion every time |
| ❌ Requires instance to stay alive | ✅ Runs independently |
| ❌ Hard to debug | ✅ CloudWatch Logs |
| ✅ No extra cost | ✅ ~$0.0003/month (negligible) |

## Configuration

### Adjust Idle Threshold
Edit `lambda/index.py`:
```python
IDLE_THRESHOLD_MINUTES = 60  # Change to 30, 90, 120, etc.
CPU_THRESHOLD = 5.0          # Change to 3.0, 10.0, etc.
```

### Adjust Check Frequency
Edit `lib/spot-watcher-stack.ts`:
```typescript
schedule: events.Schedule.rate(cdk.Duration.minutes(30))  // Change to 10, 15, 60, etc.
```

Then redeploy:
```bash
./deploy.sh
```

## Testing

### Manual Invocation
```bash
aws lambda invoke \
  --function-name SpotWatcherStack-SpotWatcherFunction \
  --region ap-south-1 \
  output.json

cat output.json
```

### View Logs
```bash
aws logs tail /aws/lambda/SpotWatcherStack-SpotWatcherFunction \
  --follow \
  --region ap-south-1
```

### Check Next Scheduled Run
```bash
aws events list-rules --region ap-south-1 --query 'Rules[?Name==`SpotWatcherStack-SpotWatcherRule*`]'
```

## Deployment Commands

```bash
# Deploy
cd spot-watcher-lambda
npm install
./deploy.sh

# Undeploy
./undeploy.sh

# View stack
aws cloudformation describe-stacks --stack-name SpotWatcherStack --region ap-south-1
```

## Cost Breakdown

- **Lambda invocations**: 2/hour × 720 hours = 1,440/month
  - Cost: $0.20 per 1M requests = **$0.0003/month**
- **Lambda execution**: ~100ms × 1,440 invocations
  - Cost: $0.0000166667 per GB-second × 0.256 GB × 0.1s × 1,440 = **$0.0006/month**
- **CloudWatch Logs**: ~1KB per invocation = 1.4MB/month
  - Cost: First 5GB free = **$0**
- **EventBridge**: First 1M events free = **$0**

**Total: ~$0.001/month (less than 1 cent)**

## Troubleshooting

### Lambda not triggering
```bash
# Check EventBridge rule
aws events describe-rule --name SpotWatcherStack-SpotWatcherRule* --region ap-south-1

# Check Lambda permissions
aws lambda get-policy --function-name SpotWatcherStack-SpotWatcherFunction --region ap-south-1
```

### Stack not deleting
```bash
# Check Lambda logs for errors
aws logs tail /aws/lambda/SpotWatcherStack-SpotWatcherFunction --region ap-south-1

# Verify instance has correct tags
aws ec2 describe-instances --region ap-south-1 --filters "Name=tag:AutoShutdown,Values=enabled"
```

### Manual cleanup
```bash
# If Lambda fails, manually delete spot stack
aws cloudformation delete-stack --stack-name <spot-stack-name> --region ap-south-1
```
