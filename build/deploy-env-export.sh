#!/bin/bash

# *********************************************************************
# Script: deploy-env-export.sh
# Author: Richard Knechtel
# Date: 07/20/2021
# *********************************************************************

# NOTE: For trying to pass variables between stages:
#       Try adding: isOutput=true
#       To all: ##vso[task.setvariable variable= ;]
#       After the semi-colon

# For checking for Blue/Green Deploys
FILE=version.cfg

# Set the Short SHA
# For Azure Pipelines:
#echo "Build Source Version = $BUILD_SOURCEVERSION"
#export SourceVersion=$BUILD_SOURCEVERSION
#echo "Source Version = $SourceVersion"
#export Short_SHA=$(echo $SourceVersion | cut -c1-8)

# For GitHub:
# Note: Comes from action.yml calling this script:
#   # Run Deploy Env Script Script
#     - name: Run the Deploy ENV Export Script
#       run: |
#         chmod +x ./build/deploy-env-export.sh
#         ./build/deploy-env-export.sh
#       env:
#         GITHUB_SHORT_SHA: ${{ env.GITHUB_SHORT_SHA }}
#         BUILD_SOURCEBRANCHTAGNAME: ${{ env.BUILD_SOURCEBRANCHTAGNAME }}
#         APP_NAME: ${{ env.APP_NAME }}
#       shell: bash

export Short_SHA=$GITHUB_SHORT_SHA

echo "Short SHA = $Short_SHA"
export BUILD_SOURCEVERSION_SHORTSHA=$Short_SHA
echo "Build Source Version Short SHA = $BUILD_SOURCEVERSION_SHORTSHA"


echo "Source Branch Name: $BUILD_SOURCEBRANCHTAGNAME"

# if pushed to develop branch then we know we're working with dev env.
if [ "$BUILD_SOURCEBRANCHTAGNAME" == 'develop' ]; then
    export DEPLOY_ENV="DEV"
elif [ "${BUILD_SOURCEBRANCHTAGNAME:0:6}" == 'dev-1-' ]; then
    export DEPLOY_ENV="DEV-1"
elif [ "${BUILD_SOURCEBRANCHTAGNAME:0:6}" == 'dev-2-' ]; then
    export DEPLOY_ENV="DEV-2"
elif [ "${BUILD_SOURCEBRANCHTAGNAME:0:6}" == 'dev-3-' ]; then
    export DEPLOY_ENV="DEV-3"
elif [ "${BUILD_SOURCEBRANCHTAGNAME:0:6}" == 'dev-4-' ]; then
    export DEPLOY_ENV="DEV-4"
# if we have a tag starting with qa- then we know we're working with qa env.
elif [[ ${BUILD_SOURCEBRANCHTAGNAME:0:3} == 'qa-' ]]; then
    export DEPLOY_ENV="QA"
# if we have a tag starting with staging- then we know we're working with staging env.
elif [[ ${BUILD_SOURCEBRANCHTAGNAME:0:8} == 'staging-' ]]; then
    export DEPLOY_ENV="STAGING"
# if we have a tag starting with prod- or security- we know we're working with prod, and we need to determine which environment (color) to push to.
elif [[ ${BUILD_SOURCEBRANCHTAGNAME:0:5} == 'prod-' ]]; then
    export DEPLOY_ENV="PROD"
elif [[ ${BUILD_SOURCEBRANCHTAGNAME:0:9} == 'security-' ]]; then
    export DEPLOY_ENV="PROD"
# if we push to master or main we know we're working with stage, and we need to determine which environment (color) to push to.
elif [ "$BUILD_SOURCEBRANCHTAGNAME" == 'master' ]; then
    export DEPLOY_ENV="DEV-1"
elif [ "$BUILD_SOURCEBRANCHTAGNAME" == 'main' ]; then
    export DEPLOY_ENV="DEV-1"
else
    # This message appears when you're building on a branch other than master or develop
    echo -n "This message appears when you're building on a branch other than master, main, develop, dev-1, dev-2, dev-3, dev-4, qa or staging, but if you are you should NOT see this message"
    return
fi

echo "DEPLOY_ENV: $DEPLOY_ENV"

export DEPLOY_ENV_LOWER=`echo "$DEPLOY_ENV" |  awk '{print tolower($0)}'`

echo "Deploy_ENV_LOWER: $DEPLOY_ENV_LOWER"

# Check if we are doing a Blue/Green Deploy
if test -f "$FILE"; then
  echo "$FILE exists setting up for Blue/Green Deploy."
  export RELEASE_COLOR=`cat version.cfg | grep -i $DEPLOY_ENV_LOWER | egrep -io "blue|green" | awk -F ':' '{ print toupper(substr( $0, 1, 1 ) ) tolower(substr($0,2)) ; }'`
  export RELEASE_COLOR_UPPER=`echo $RELEASE_COLOR | awk '{print toupper($0)}'`
else
    export S3_KEY="$APP_NAME/$DEPLOY_ENV"
fi

echo "Exported $DEPLOY_ENV vars: S3_KEY: $S3_KEY"
if [ ! -z ${RELEASE_COLOR} ]; then
    echo "Exported release color to $RELEASE_COLOR"
fi

# For GitHub:
echo "Env Vars to send back to GitHub Actions"
echo $BUILD_SOURCEVERSION_SHORTSHA
echo $DEPLOY_ENV
echo $DEPLOY_ENV_LOWER
echo $S3_KEY
echo $RELEASE_COLOR
echo $RELEASE_COLOR_UPPER

echo "BUILD_SOURCEVERSION_SHORTSHA=$BUILD_SOURCEVERSION_SHORTSHA" >> "$GITHUB_ENV"
echo "DEPLOY_ENV=$DEPLOY_ENV" >> "$GITHUB_ENV"
echo "DEPLOY_ENV_LOWER=$DEPLOY_ENV_LOWER" >> "$GITHUB_ENV"
echo "S3_KEY=$S3_KEY" >> "$GITHUB_ENV"
echo "RELEASE_COLOR=$RELEASE_COLOR" >> "$GITHUB_ENV"
echo "RELEASE_COLOR_UPPER=$RELEASE_COLOR_UPPER" >> "$GITHUB_ENV"
