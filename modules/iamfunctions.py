# ###################################################################################
# Script/module: modules\iamfunctions.py
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This is a module of AWS IAM Functions
# Python Version: 3.10.x
#
#
# ###################################################################################

#---------------------------------------------------------[Imports]------------------------------------------------------

import boto3
import csv
import datetime
import io
import json
import sys
import time

from datetime import datetime, timezone, timedelta

from botocore.exceptions import ClientError

from classes.notifyslack import Slack_Tools

from config import awsiamsecurityreport as config

#---------------------------------------------------------[General Initializations]--------------------------------------------------------

# ---------------------------------------------------------[Slack Initializations]--------------------------------------------------------

# Get if we need to send slack notifications (True/False):
global send_slack_notify
try:
  send_slack_notify = ast.literal_eval(os.getenv('SEND_SLACK_NOTIFY'))
except Exception:
  send_slack_notify = False

# Initialize the Slack class
global slacktools
slacktools = Slack_Tools(config.Environment)

#---------------------------------------------------------[Boto3 Initializations]--------------------------------------------------------

# Instantiate Boto3 IAM Client
iam_client = boto3.client("iam")

# Instantiate Boto3 STS Client
sts_client = boto3.client("sts")

# ---------------------------------------------------------[Functions]----------------------------------------------------

# ###################################################################################
# Function: generate_and_get_credential_report
def generate_and_get_credential_report(lambdaname, iamlogger):
  """
  Function: generate_and_get_credential_report
  Description: Ensure a fresh IAM credential report exists, then fetch and return it as CSV text.
  Parameters: Logger
  Return: CSV Text
  """
  
  credresponse = None # Default until set
  report_response = None # Default until set
  
  try:
    # Ref: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/iam/client/generate_credential_report.html
    credresponse = iam_client.generate_credential_report()
    iamlogger.info(f"{lambdaname}: generate_and_get_credential_report() Response: {credresponse}")

  except ClientError as ce:
    # If it's already generating or recently generated, this may error; usually safe to ignore.
    iamlogger.error(f"{lambdaname}: generate_and_get_credential_report() generate_credential_report returned error (often safe to ignore): {ce}")

  # Poll until report is ready
  for _ in range(10):
    try:
      # Ref: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/iam/client/get_credential_report.html
      report_response = iam_client.get_credential_report()
      content = report_response["Content"]

      return content.decode("utf-8")

    except ClientError as ce:
      if ce.response["Error"]["Code"] in ("ReportNotPresent", "ReportInProgress"):
        time.sleep(2)
        continue
      else:
        raise

    except Exception as e:
      iamlogger.error("{lambdaname}: generate_and_get_credential_report() We had some unforseen error!")
      iamlogger.error("Exception Information= ")
      iamlogger.error(str(e))
      iamlogger.error(sys.exc_info()[0])
      iamlogger.error(sys.exc_info()[1])
      iamlogger.error(sys.exc_info()[2])
      if send_slack_notify:
        slacktools.notify_slack("{0} Lambda", "{0} Lambda - generate_and_get_credential_report() had an unforseen Error: {1} \n {2}".format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')

  raise RuntimeError("Unable to retrieve IAM credential report after multiple attempts")

# ###################################################################################
# Function: get_iam_user
def get_iam_user(lambdaname, iam_user, iamlogger):
  """
  Function: get_iam_user
  Description: Get an IAM User
  Parameters: IAM Username
              Logger
  Return: JSON (IAM User)
  """

  try:
    # Ref: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/iam/client/get_user.html
    userjson = iam_client.get_user(UserName=iam_user)
    # iamlogger.info(f"{lambdaname}: get_iam_user() User Response: {userjson}")

  except ClientError as ce:
    iamlogger.error(f'{lambdaname} had an error. See the Error Code and Message for details.')
    iamlogger.error(f"{lambdaname}: Couldn't retrieve IAM User: {0}".format(iam_user))
    iamlogger.error('Error Code: {0}'.format(ce.response['Error']['Code']))
    iamlogger.error('Error Message: {0}'.format(ce.response['Error']['Message']))
    if self.send_slack_notify:
      self.slacktools.notify_slack_prod('AWS Access Key Lambda', 'AWS Access Key Lambda - get_iam_user() had an Error: Error Code: {0} - Error Message: {1}'.format(ce.response['Error']['Code'], ce.response['Error']['Message']), '')
    raise Exception("Couldn't retrieve IAM User: {0}".format(iam_user))

  except Exception as e:
    config.HasError = True
    iamlogger.error('We had some unforseen error!')
    iamlogger.error('Exception Information= ')
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
        slacktools.notify_slack_prod('{lambdaname} Lambda', '{lambdaname} Lambda - get_iam_user() had an unforseen Error: {1} \n {2}'.format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')

  return userjson

# ###################################################################################
# Function: get_iam_user_email_tag_value
def get_iam_user_email_tag_value(lambdaname, iam_user, iamlogger):
  """
  Function: get_iam_user
  Description: Get an IAM User
  Parameters: IAM Username
              Logger
  Return: string (Email Address Tag Value)
  """
  
  userjson = None
  tags = None
  tag_value = None
  
  try:
    userjson = get_iam_user(lambdaname, iam_user, iamlogger)
    # iamlogger.info(f"{lambdaname}: get_iam_user_email_tag_value() User Json: \n {json.dumps(userjson, indent=2, default=str)}")
    
    tags = userjson["User"].get("Tags", [])
    
    for tag in tags:
      if tag["Key"] == "Email":
        tag_value = tag["Value"]
        break
      else:
        tag_value = "None"

  except Exception as e:
    config.HasError = True
    iamlogger.error('We had some unforseen error!')
    iamlogger.error('Exception Information= ')
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
        slacktools.notify_slack_prod('{lambdaname} Lambda', '{lambdaname} Lambda - get_iam_user_email_tag_value() had an unforseen Error: {1} \n {2}'.format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')

  return tag_value

# ******************************************************************************
# AWS IAM Password Functions
# ******************************************************************************

# ###################################################################################
# Function: get_iam_user_list_paswords_old
def get_iam_user_list_paswords_old(lambdaname, iam_user, iamlogger):
  """
  Function: get_iam_user_list_paswords_old
  Description: Get an IAM User List whoes Passwords are over 90 days old
  Parameters: IAM Username
              Logger
  Return: dict - list (users)
  """

  user_list = None

  try:

    # Ref: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/iam/client/list_access_keys.html
    user_access_keys = iam_client.list_access_keys(UserName=iam_user)
    user_access_keys = user_access_keys.get("AccessKeyMetadata", [])

  except ClientError as ce:
    iamlogger.error(f'{lambdaname} had an error. See the Error Code and Message for details.')
    iamlogger.errorf("{lambdaname}: Couldn't retrieve IAM User: {0}".format(iam_user))
    iamlogger.error('Error Code: {0}'.format(ce.response['Error']['Code']))
    iamlogger.error('Error Message: {0}'.format(ce.response['Error']['Message']))
    if self.send_slack_notify:
      self.slacktools.notify_slack_prod('{0} Lambda', '{0} Lambda - get_iam_user_list_paswords_old() had an Error: Error Code: {1} - Error Message: {2}'.format(lambdaname, ce.response['Error']['Code'], ce.response['Error']['Message']), '')
    raise Exception("Couldn't retrieve IAM User: {0}".format(iam_user))

  except Exception as e:
    config.HasError = True
    iamlogger.error('We had some unforseen error!')
    iamlogger.error('Exception Information= ')
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
        slacktools.notify_slack_prod('{lambdaname} Lambda', '{lambdaname} Lambda - get_iam_user_list_paswords_old() had an unforseen Error: {1} \n {2}'.format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')

  return user_list

# ******************************************************************************
# AWS IAM Access Key Functions
# ******************************************************************************

# ###################################################################################
# Function: get_iam_user_access_keys
def get_iam_user_access_keys(lambdaname, iam_user, iamlogger):
  """
  Function: get_iam_user_access_keys
  Description: Get an IAM User Access Keys
  Parameters: IAM Username
              Logger
  Return: dict - list (Access keys)
  """

  user_access_keys = None

  try:

    # Ref: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/iam/client/list_access_keys.html
    user_access_keys = iam_client.list_access_keys(UserName=iam_user)
    user_access_keys = user_access_keys.get("AccessKeyMetadata", [])

  except ClientError as ce:
    iamlogger.error(f'{lambdaname} had an error. See the Error Code and Message for details.')
    iamlogger.error(f"{lambdaname}: Couldn't retrieve IAM User: {0}".format(iam_user))
    iamlogger.error('Error Code: {0}'.format(ce.response['Error']['Code']))
    iamlogger.error('Error Message: {0}'.format(ce.response['Error']['Message']))
    if self.send_slack_notify:
      self.slacktools.notify_slack_prod('{0} Lambda', '{0} Lambda - get_iam_user_access_keys() had an Error: Error Code: {1} - Error Message: {2}'.format(lambdaname, ce.response['Error']['Code'], ce.response['Error']['Message']), '')
    raise Exception("Couldn't retrieve IAM User: {0}".format(iam_user))

  except Exception as e:
    config.HasError = True
    iamlogger.error('We had some unforseen error!')
    iamlogger.error('Exception Information= ')
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
        slacktools.notify_slack_prod('{lambdaname} Lambda', '{lambdaname} Lambda - get_iam_user_access_keys() had an unforseen Error: {1} \n {2}'.format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')

  return user_access_keys

# ###################################################################################
# Function: get_acceses_key_id
def get_acceses_key_id(lambdaname, iam_user, last_rotated_date, iamlogger):
  """
  Function: get_acceses_key_id
  Description: Get an IAM User Access Key ID
  Parameters: Last Rotated Date
              Logger
  Return: string (Access Key ID)
  """

  access_key_id = None

  try:

    # Ref: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/iam/client/list_access_keys.html
    user_access_keys = iam_client.list_access_keys(UserName=iam_user)
    user_access_keys = user_access_keys.get("AccessKeyMetadata", [])
    
    for access_key in user_access_keys:
      create_date = access_key["CreateDate"]
      if create_date == last_rotated_date:
        access_key_id = access_key["AccessKeyId"]
   

  except ClientError as ce:
    iamlogger.error(f'{lambdaname} had an error. See the Error Code and Message for details.')
    iamlogger.error(f"{lambdaname}: Couldn't retrieve IAM User: {0}".format(iam_user))
    iamlogger.error('Error Code: {0}'.format(ce.response['Error']['Code']))
    iamlogger.error('Error Message: {0}'.format(ce.response['Error']['Message']))
    if self.send_slack_notify:
      self.slacktools.notify_slack_prod('AWS Access Key Lambda', 'AWS Access Key Lambda - get_acceses_key_id() had an Error: Error Code: {0} - Error Message: {1}'.format(ce.response['Error']['Code'], ce.response['Error']['Message']), '')
    raise Exception("Couldn't retrieve IAM User: {0}".format(iam_user))

  except Exception as e:
    config.HasError = True
    iamlogger.error('We had some unforseen error!')
    iamlogger.error('Exception Information= ')
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
        slacktools.notify_slack_prod('{lambdaname} Lambda', '{lambdaname} Lambda - get_acceses_key_id() had an unforseen Error: {1} \n {2}'.format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')

  return access_key_id
