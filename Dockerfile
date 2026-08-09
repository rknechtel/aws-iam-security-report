# ----------------------------------------------------------------------
# Create aws-iam-security-report Image/Container based on Ubuntu
# ----------------------------------------------------------------------

# *********************************************************************
# Note: 
# Replace: 123456789012
# With your AWS Account Number
# *********************************************************************

# ----------------------------------------------------------------------
# Build:
# sudo docker build -t aws-iam-security-report .
#
# See if image built:
# docker image ls
#
# Push container to ECR:
# aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com
# docker tag [IMAGE ID] 123456789012.dkr.ecr.us-east-1.amazonaws.com/operations/aws-iam-security-report:[TAG]
# docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/operations/aws-iam-security-report:[TAG]
# ----------------------------------------------------------------------

# Note: Removed DatDog Extension - was causing errors:
# TELEMETRY	Name: datadog-agent	State: Subscribed	Types: [Extension, Function, Platform]
# EXTENSION	Name: datadog-agent	State: Ready	Events: [INVOKE, SHUTDOWN]
# DD_EXTENSION | ERROR | Error shipping data: Some(403) Failed to send request after 3 attempts
# Ref:
# https://123456789012-tutobqij.us-east-1.console.aws.amazon.com/cloudwatch/home?region=us-east-1#logsV2:log-groups/log-group/$252Faws$252Flambda$252Faws-iam-security-report-prod/log-events/2025$252F12$252F30$252F$255B$2524LATEST$255D96a71c38cea7436f87f86590a95471d1


# Use the official AWS Lambda Python base image
FROM public.ecr.aws/lambda/python:3.11 AS base

# Check Python version:
RUN python3 --version

# Copy requirements and install
COPY requirements.txt .
RUN pip install --upgrade pip && \
  pip install --no-cache-dir -r requirements.txt

# Datadog extension
# FROM public.ecr.aws/datadog/lambda-extension:81 AS datadog_extension

# Final image
FROM base

LABEL com.amazonaws.ecs.ecr-repository-name="operations/aws-iam-security-report"
# LABEL com.datadoghq.tags.service="aws-iam-security-report"

# Copy Datadog extension
# COPY --from=datadog_extension /opt/ /opt/

# Set environment variables for Datadog
# ENV AWS_LAMBDA_EXEC_WRAPPER="/opt/datadog_wrapper"
# ENV DD_FLUSH_TO_LOG="true"

# Copy function code
COPY classes/ classes/
COPY config/ config/
COPY modules/ modules/
COPY lambda_function.py .
COPY __init__.py .
COPY _name.py .
COPY _version.py .

# Set the CMD to your handler
CMD ["lambda_function.lambda_handler"]
