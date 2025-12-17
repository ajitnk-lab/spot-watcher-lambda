import * as cdk from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as events from 'aws-cdk-lib/aws-events';
import * as targets from 'aws-cdk-lib/aws-events-targets';
import * as iam from 'aws-cdk-lib/aws-iam';
import { Construct } from 'constructs';

export class SpotWatcherStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    // Lambda function
    const watcherFunction = new lambda.Function(this, 'SpotWatcherFunction', {
      runtime: lambda.Runtime.PYTHON_3_11,
      handler: 'index.lambda_handler',
      code: lambda.Code.fromAsset('lambda'),
      timeout: cdk.Duration.seconds(60),
      memorySize: 256,
      description: 'Monitors spot instances and deletes idle stacks',
    });

    // Grant permissions
    watcherFunction.addToRolePolicy(new iam.PolicyStatement({
      actions: [
        'ec2:DescribeInstances',
        'ec2:DescribeSpotFleetRequests',
        'ec2:CancelSpotFleetRequests',
        'ec2:TerminateInstances',
        'ec2:DeleteRoute',
        'ec2:DisassociateRouteTable',
        'ec2:DeleteRouteTable',
        'ec2:DeleteSubnet',
        'ec2:DeleteSecurityGroup',
        'ec2:DetachInternetGateway',
        'ec2:DeleteInternetGateway',
        'ec2:DeleteVpc',
        'ec2:ReleaseAddress',
        'ec2:DisassociateAddress',
        'cloudwatch:GetMetricStatistics',
        'cloudformation:DeleteStack',
        'cloudformation:DescribeStacks',
        'cloudformation:ListStacks',
        'cloudformation:ListStackResources',
        'iam:DeleteRole',
        'iam:DeleteRolePolicy',
        'iam:DetachRolePolicy',
        'iam:DeleteInstanceProfile',
        'iam:RemoveRoleFromInstanceProfile'
      ],
      resources: ['*']
    }));

    // EventBridge rule - runs every 30 minutes
    const rule = new events.Rule(this, 'SpotWatcherRule', {
      schedule: events.Schedule.rate(cdk.Duration.minutes(30)),
      description: 'Triggers spot instance idle checker every 30 minutes'
    });

    rule.addTarget(new targets.LambdaFunction(watcherFunction));

    // Outputs
    new cdk.CfnOutput(this, 'LambdaFunctionName', {
      value: watcherFunction.functionName,
      description: 'Spot Watcher Lambda Function Name'
    });

    new cdk.CfnOutput(this, 'LambdaFunctionArn', {
      value: watcherFunction.functionArn,
      description: 'Spot Watcher Lambda Function ARN'
    });
  }
}
