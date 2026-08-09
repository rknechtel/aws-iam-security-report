#!/bin/bash

# *********************************************************************
# Script: buildlambdacontainer.sh
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This will build the aws-iam-security-report 
#               Lambda Container
# Example Call (bash/dash):
#   buildlambdacontainer.sh
# *********************************************************************

# *********************************************************************
# Note: 
# Replace: 123456789012
# With your AWS Account Number
# *********************************************************************

echo
echo "Running container build for aws-iam-security-report Lambda"
echo

# Login to ECR (replace 123456789012 and us-east-1)
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Create repo if it doesn't exist
# aws ecr create-repository --repository-name aws-iam-security-report --region us-east-1 || true

# Build, tag, and push
# docker build -t aws-iam-security-report .
# docker tag aws-iam-security-report:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/operations/aws-iam-security-report:latest
docker buildx create --use --name amd64-builder 2>/dev/null || docker buildx use amd64-builder || true
docker buildx build \
  --platform linux/amd64 \
  --load \
  -t 123456789012.dkr.ecr.us-east-1.amazonaws.com/operations/aws-iam-security-report:latest \
  -f Dockerfile

docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/operations/aws-iam-security-report:latest


