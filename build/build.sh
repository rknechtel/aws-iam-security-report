#!/bin/bash

# *********************************************************************
# Script: build.sh
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This will build the aws-iam-security-report Lambda
# Example Call (bash/dash):
#   build.sh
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

python3.11 -m venv $CURRENT_PATH/v-env
# echo "Is v-env created?"
# ls -al $CURRENT_PATH/v-env


echo "Activate v-env"
source $CURRENT_PATH/v-env/bin/activate

# echo "Check if Python3 is available in v-env:"
# $CURRENT_PATH/v-env/bin/pip3.10 --version

echo "Upgrade pip"
$CURRENT_PATH/v-env/bin/pip3.11 install --upgrade pip

echo "Install requirements"
$CURRENT_PATH/v-env/bin/pip3.11 install -r requirements.txt

echo "Run a Python3.11 Compile to prevent a syntax-broken zip file from shipping."
$CURRENT_PATH/v-env/bin/python3.11 -m py_compile *.py

cd build

echo
echo "Copying needed files for Lambda to v-env site packages folder"
echo

cp -r ../classes ../v-env/lib/python3.10/site-packages
cp -r ../config ../v-env/lib/python3.10/site-packages
cp -r ../modules ../v-env/lib/python3.10/site-packages
cp -r ../lambda_function.py ../v-env/lib/python3.10/site-packages
cp -r ../__init__.py ../v-env/lib/python3.10/site-packages

echo
echo "creating Lambda zip file"
echo
cd ../v-env/lib/python3.10/site-packages/
zip -r9 lambda.zip *
mv lambda.zip ../../../../

cd ../../../../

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
