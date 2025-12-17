import boto3
import json
from datetime import datetime, timedelta

cloudwatch = boto3.client('cloudwatch')
ec2 = boto3.client('ec2')
cfn = boto3.client('cloudformation')

IDLE_THRESHOLD_MINUTES = 5  # TEST: 5 minutes instead of 60
CPU_THRESHOLD = 5.0

def lambda_handler(event, context):
    print(f"[{datetime.utcnow()}] TEST MODE: Starting spot instance idle check (5 min threshold)")
    
    # Find all instances with AutoShutdown tag
    response = ec2.describe_instances(
        Filters=[
            {'Name': 'tag:AutoShutdown', 'Values': ['enabled']},
            {'Name': 'instance-state-name', 'Values': ['running']}
        ]
    )
    
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']
            check_instance(instance_id, instance)
    
    return {'statusCode': 200, 'body': 'Check completed'}

def check_instance(instance_id, instance):
    print(f"Checking instance: {instance_id}")
    
    # Get CloudFormation stack name from tags
    stack_name = None
    spot_fleet_id = None
    
    for tag in instance.get('Tags', []):
        if tag['Key'] == 'aws:cloudformation:stack-name':
            stack_name = tag['Value']
            break
        elif tag['Key'] == 'aws:ec2spot:fleet-request-id':
            spot_fleet_id = tag['Value']
    
    # If no direct stack name, find it from Spot Fleet
    if not stack_name and spot_fleet_id:
        print(f"Finding stack from Spot Fleet: {spot_fleet_id}")
        stack_name = find_stack_from_spot_fleet(spot_fleet_id)
    
    if not stack_name:
        print(f"No stack name found for {instance_id}")
        return
    
    print(f"Instance {instance_id} belongs to stack: {stack_name}")
    
    # Get CPU metrics for last 5 minutes (TEST)
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(minutes=IDLE_THRESHOLD_MINUTES)
    
    response = cloudwatch.get_metric_statistics(
        Namespace='AWS/EC2',
        MetricName='CPUUtilization',
        Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
        StartTime=start_time,
        EndTime=end_time,
        Period=60,  # 1-minute periods for test
        Statistics=['Average']
    )
    
    if not response['Datapoints']:
        print(f"No metrics for {instance_id} yet (instance may be new)")
        return
    
    # Check if all datapoints are below threshold
    datapoints = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])
    avg_cpu = sum(d['Average'] for d in datapoints) / len(datapoints)
    
    print(f"TEST: Instance {instance_id}: Avg CPU over {len(datapoints)} datapoints = {avg_cpu:.2f}%")
    
    if avg_cpu < CPU_THRESHOLD and len(datapoints) >= 3:  # At least 3 minutes of data
        print(f"🔴 TEST: Instance {instance_id} is IDLE. Deleting stack: {stack_name}")
        try:
            cfn.delete_stack(StackName=stack_name)
            print(f"✅ TEST: Stack deletion initiated: {stack_name}")
        except Exception as e:
            print(f"❌ TEST: Failed to delete stack {stack_name}: {e}")
    else:
        print(f"✅ TEST: Instance {instance_id} is ACTIVE (CPU: {avg_cpu:.2f}%)")

def find_stack_from_spot_fleet(spot_fleet_id):
    """Find CloudFormation stack that created this Spot Fleet"""
    try:
        # List all stacks
        paginator = cfn.get_paginator('list_stacks')
        for page in paginator.paginate(StackStatusFilter=['CREATE_COMPLETE', 'UPDATE_COMPLETE']):
            for stack_summary in page['StackSummaries']:
                stack_name = stack_summary['StackName']
                
                # Get stack resources
                try:
                    resources = cfn.list_stack_resources(StackName=stack_name)
                    for resource in resources['StackResourceSummaries']:
                        if resource['ResourceType'] == 'AWS::EC2::SpotFleet':
                            if resource['PhysicalResourceId'] == spot_fleet_id:
                                print(f"Found stack {stack_name} for Spot Fleet {spot_fleet_id}")
                                return stack_name
                except Exception as e:
                    continue
        
        print(f"No stack found for Spot Fleet {spot_fleet_id}")
        return None
    except Exception as e:
        print(f"Error finding stack: {e}")
        return None
