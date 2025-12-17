#!/usr/bin/env node
import 'source-map-support/register';
import * as cdk from 'aws-cdk-lib';
import { SpotWatcherStack } from '../lib/spot-watcher-stack';

const app = new cdk.App();

new SpotWatcherStack(app, 'SpotWatcherStack', {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT,
    region: 'ap-south-1'  // Mumbai region
  },
  description: 'Automated spot instance idle monitoring and stack deletion'
});
