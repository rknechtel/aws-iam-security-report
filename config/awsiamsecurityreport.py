# ###################################################################################
# Script/module:  config\awspasswordconfig.py
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This is a module of configurations for lambda_function.py
# Python Version: 3.8.x
#
# ###################################################################################

# *********************************************************************
# Note: 
# Replace: 123456789012
# With your AWS Account Number
# *********************************************************************

# ---------------------------------------------------------[Imports]--------------------------------------------------------

import os

# ---------------------------------------------------------[Initialisations]--------------------------------------------------------

# Get environment variables:
global BASEDIR

# Parameters to Script:
global ThisScript

global Environment
Environment = os.getenv('ENVIRONMENT')

# Logging:
global LogPath
global LogFile
global LogLevel
global DBLambdaLogger

# Envionrment Account ID
global AccountId
# Example Only:
# AccountId = "123456789012"

# IAM Role ARN
global IamRoleArn

# CloudWatch Log Group and Log Group ARN
global CloudWatchLogGroup
global CloudWatchLogGroupArn

# Errors
global HasError
HasError = False

# Secrets Manager
global SecretsManagerUrl
SecretsManagerUrl = "https://secretsmanager.us-east-1.amazonaws.com"
global Region
Region = "us-east-1"

global OS_WINDOWS
OS_WINDOWS = 'windows'

global OS_LINUX
OS_LINUX = 'linux'

global OS_MAC
OS_MAC = 'mac'


# Configurable via environment variables
global ROTATION_THRESHOLD_DAYS
global METRIC_NAMESPACE
global METRIC_NAME_NON_COMPLIANT
global SNS_TOPIC_ARN


ROTATION_THRESHOLD_DAYS = int(os.getenv("ROTATION_THRESHOLD_DAYS", "90"))
METRIC_NAMESPACE = os.getenv("METRIC_NAMESPACE", "IAM/Security")
METRIC_NAME_NON_COMPLIANT = os.getenv("METRIC_NAME_NON_COMPLIANT", "AccessKeysOver90Days")
# SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:123456789012:security-alerts")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")

# Per password policy - must change password every 90 days
global MAX_PASSWORD_AGE_DAYS
MAX_PASSWORD_AGE_DAYS = int(os.getenv("MAX_PASSWORD_AGE_DAYS", "90"))

# If password age is greater than or equal to this number - revoke console login.
global FINAL_PASSWORD_AGE_DAYS
FINAL_PASSWORD_AGE_DAYS = 120

global FINAL_ACCESSKEY_AGE_DAYS
FINAL_ACCESSKEY_AGE_DAYS = int(os.getenv("FINAL_ACCESSKEY_AGE_DAYS", "120"))

# O365 Email
global ENTRA_SECRET
global TENANT_ID
global APPLICATION_CLIENT_ID
global CLIENT_SECRET
global SCOPES
global SENDER_UPN
global CC_RECIPIENTS

ENTRA_SECRET = "Security/AWSAccessKeyLambdaEntraSecret"
SENDER_UPN = "automation@yourcompany.com"
CC_RECIPIENTS = "automation@yourcompany.com"
SCOPES = ["https://graph.microsoft.com/.default"]

# --------------------------------------------------------------------


