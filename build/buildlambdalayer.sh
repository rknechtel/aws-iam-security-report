#!/bin/bash

# *********************************************************************
# Script: buildlambdalayer.sh
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This will build the /aws-iam-security-report Lambda
# Example Call (bash/dash):
#   buildlambdalayer.sh
#
#
# *********************************************************************

echo
echo "Running build for aws-iam-security-report Lambda"
echo

echo "Creating v-env folder and requirements"

echo "Current path is:"
CURRENT_PATH=`pwd`
echo $CURRENT_PATH

# echo "Check Python version:"
# python3.10 --version

echo "Create v-env"

if [ -d "$CURRENT_PATH/v-env" ]; then
  echo "$CURRENT_PATH/v-env exist - deleting."
  rm -rf $CURRENT_PATH/v-env
fi

python3.10 -m venv $CURRENT_PATH/v-env
# echo "Is v-env created?"
# ls -al $CURRENT_PATH/v-env


echo "Activate v-env"
source $CURRENT_PATH/v-env/bin/activate

# echo "Check if Python3 is available in v-env:"
# $CURRENT_PATH/v-env/bin/pip3.10 --version

echo "Upgrade pip"
$CURRENT_PATH/v-env/bin/pip3.10 install --upgrade pip

echo "Instal MSGraph dependancies"

mkdir $CURRENT_PATH/python
$CURRENT_PATH/v-env/bin/pip3.10 install msgraph-sdk azure-identity microsoftgraph-python -t ~/work/python/
cd python
zip -r ../msgraph-layer.zip .
cd ..
mv msgraph-layer.zip ../../../../

rmdir work


echo "Path is:"
pwd
echo "See if zip file is there"
ls -al *.zip

echo
echo "Finished running build for aws-iam-security-report Lambda"
echo
# Lets get out of here!
exit 0

# END
