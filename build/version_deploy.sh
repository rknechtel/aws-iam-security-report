#!/bin/bash

# *********************************************************************
# Script: version_deploy.sh
# Author: Richard Knechtel
# Date: 07/20/2021
# *********************************************************************

# *********************************************************************
# Note: 
# Replace: 123456789012
# With your AWS Account Number
# *********************************************************************

# Safety First!
set -exo pipefail 

echo "Lambda Base Name: $LAMBDA_BASE_NAME"
echo "DEPLOY_ENV_LOWER: $DEPLOY_ENV_LOWER"

# Variables as CAPS
if [[ -z "$RELEASE_COLOR" ]]; then
  LAMBDA_FUNCTION_NAME=$LAMBDA_BASE_NAME-$DEPLOY_ENV_LOWER
elif [[ "$RELEASE_COLOR" == "Blue" || "$RELEASE_COLOR" == "Green" ]]; then
  LAMBDA_FUNCTION_NAME=$LAMBDA_BASE_NAME$RELEASE_COLOR-$DEPLOY_ENV_LOWER
fi

# Set the Lambda Function Name Environment Variable to use later
echo "Lambda Function Name: $LAMBDA_FUNCTION_NAME"

{
  DEV_ACCOUNT="123456789012"
  QA_ACCOUNT="123456789012"
  STAGE_ACCOUNT="123456789012"
  PROD_ACCOUNT="123456789012"
} &> /dev/null

# This function checks which environment to deploy to stage or prod. 
Deploy_Versions() {

if [[ $DEPLOY_ENV == "STAGING" ]]; then
    echo "Setting up temp profile based on STAGING env"
    Assume_Role $STAGE_ACCOUNT
    echo "Checking that the $LAMBDA_FUNCTION_NAME Function exists"
    Check_For_Existing_Function $LAMBDA_FUNCTION_NAME
    echo "Deploying to $LAMBDA_FUNCTION_NAME environment"
    Update_Function_Code $LAMBDA_FUNCTION_NAME
    
elif [[ $DEPLOY_ENV == "PROD" ]]; then
    echo "Setting up temp profile based on PROD env"
    Assume_Role $PROD_ACCOUNT
    echo "Checking that the $LAMBDA_FUNCTION_NAME Function exists"
    Check_For_Existing_Function $LAMBDA_FUNCTION_NAME
    echo "Deploying to $LAMBDA_FUNCTION_NAME environment"
    Update_Function_Code $LAMBDA_FUNCTION_NAME

elif [ $DEPLOY_ENV == "DEV" ] || [ $DEPLOY_ENV == "DEV-1" ] || [ $DEPLOY_ENV == "DEV-2" ] || [ $DEPLOY_ENV == "DEV-3" ] || [ $DEPLOY_ENV == "DEV-4" ]; then
    echo "Setting up temp profile based on DEV env"
    Assume_Role $DEV_ACCOUNT
    echo "Checking that $LAMBDA_FUNCTION_NAME exists"
    Check_For_Existing_Function $LAMBDA_FUNCTION_NAME
    echo "Deploying to $LAMBDA_FUNCTION_NAME"
    Update_Function_Code $LAMBDA_FUNCTION_NAME

elif [[ $DEPLOY_ENV == "QA" ]]; then
    echo "Setting up temp profile based on QA env"
    Assume_Role $QA_ACCOUNT
    echo "Checking that $LAMBDA_FUNCTION_NAME exists"
    Check_For_Existing_Function $LAMBDA_FUNCTION_NAME
    echo "Deploying to $LAMBDA_FUNCTION_NAME"
    Update_Function_Code $LAMBDA_FUNCTION_NAME

else
    echo "DANGER, DANGER, Will Robinson! Something went wrong, possibly check your spelling of blue/green and dev/qa/staging/prod" &&
    exit 1; 
 fi

}

# Function to ensure the lambda function exists, if not we will exit the script:
Check_For_Existing_Function(){
    FUNCTION=$1
    # if aws lambda get-function --function-name $LAMBDA_FUNCTION_NAME --profile GitHub-Temp --query 'Configuration.FunctionName'; then
    if aws lambda get-function --function-name $LAMBDA_FUNCTION_NAME --query 'Configuration.FunctionName'; then
        echo "Lambda Function: $LAMBDA_FUNCTION_NAME exists, continuing"
    else
        echo "Lambda Function: $LAMBDA_FUNCTION_NAME does not exist, exiting!" && 
        exit 1 ;
    fi
}

# Function to update the Lambda Function Code 
Update_Function_Code() {
  # S3_BUCKET comes from GitHub action.yml
  # S3_FILE_KEY comes from GitHub action.yml
  # aws lambda update-function-code --function-name $LAMBDA_FUNCTION_NAME --s3-bucket $S3_BUCKET --s3-key $S3_FILE_KEY --profile GitHub-Temp
  aws lambda update-function-code --function-name $LAMBDA_FUNCTION_NAME --s3-bucket $S3_BUCKET --s3-key $S3_FILE_KEY
}

# Assume Deployer Role
Assume_Role() {

AWS_ACCOUNT=$1

# echo "SCRIPT_AWS_ACCESS_KEY_ID: $SCRIPT_AWS_ACCESS_KEY_ID, SCRIPT_AWS_SECRET_ACCESS_KEY: $SCRIPT_AWS_SECRET_ACCESS_KEY, SCRIPT_AWS_SESSION_TOKEN: $SCRIPT_AWS_SESSION_TOKEN"

# aws sts get-caller-identity

# Mask the command output from showing in the GitHub Logs!!
# {
#   aws configure set aws_access_key_id $SCRIPT_AWS_ACCESS_KEY_ID --profile GitHub-Temp
#   aws configure set aws_secret_access_key $SCRIPT_AWS_SECRET_ACCESS_KEY --profile GitHub-Temp
#   aws configure set aws_session_token $SCRIPT_AWS_SESSION_TOKEN --profile GitHub-Temp
#   aws configure set region $AWS_REGION --profile GitHub-Temp 
# } &> /dev/null



}

# Main:
Deploy_Versions
