# ###################################################################################
# Script/module: modules\iamcredentialreportfunctions.py
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This is a module of AWS IAM Credential Report functions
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

from classes.notifyslack import Slack_Tools

from config import awsiamsecurityreport as config
from modules import genericfunctions as genfunc
from modules import iamfunctions as iamfunct
from modules import o365email as email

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

# Instantiate Boto3 CloudWatch Client
cloudwatch_client = boto3.client("cloudwatch")

# Instantiate Boto3 SNS Client
sns_client = boto3.client("sns")

# Instantiate Boto3 STS Client
sts_client = boto3.client("sts")

# ---------------------------------------------------------[Functions]----------------------------------------------------


# ###################################################################################
# Function: generate_iam_credential_report
def generate_iam_credential_report(lambdaname, iamlogger):
  """
  Function: generate_iam_credential_report
  Description: Generate the IAM Credential Report and publish non-compliance
    - Fetches IAM credential report
    - Determines if each user's active keys have been rotated in the last ROTATION_THRESHOLD_DAYS
    - Logs and returns non-compliant keys (older than threshold days)
    - Publishes a custom CloudWatch metric with the non-compliant key count
    - Sends an SNS email (via topic) listing non-compliant keys
  Parameters: Logger
  Return: 
  """

  csv_text = None
  
  try:
    iamlogger.info(f"{lambdaname}: generate_iam_credential_report()")
    csv_text = iamfunct.generate_and_get_credential_report(lambdaname, iamlogger)

  except Exception as e:
    result = False # We had an error
    iamlogger.error(f"{lambdaname}: generate_iam_credential_report() We had some unforseen error!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])  
  
  
  return csv_text

# ###################################################################################
# Function: parse_credential_report
def parse_credential_report(lambdaname, csv_text: str, iamlogger):
  """
  Function: parse_credential_report
  Description: Parse the IAM credential report CSV text into a list of dicts.
  Parameters: CV Text
              Logger
  Return: list of CSV Dictionary Reader
  """

  try:
    csv_file = io.StringIO(csv_text)
    reader = csv.DictReader(csv_file)

  except Exception as e:
    iamlogger.error(f"{lambdaname}: parse_credential_report() We had some unforseen error!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
      slacktools.notify_slack("{0} Lambda", "aws-iam-security-report Lambda - parse_credential_report() had an unforseen Error: {1} \n {2}".format(lambdaname, sys.exc_info()[0], sys.exc_info()[1]), '')
  
  return list(reader)


# ###################################################################################
# Function: parse_aws_datetime
# def parse_aws_datetime(dt_str: str | None) -> datetime | None:
def parse_aws_datetime(dt_str: str | None, iamlogger):
  """
  Function: parse_aws_datetime
  Description: Parse AWS ISO Dates with UTC ("Zulu") timezone.
  Parameters: AWS ISO Date String
  Return: None if the value is 'N/A' or empty.
          Example format: '2024-01-15T12:34:56+00:00'
  """
  if not dt_str or dt_str == "N/A":
    return None

  # Returns an ISO Date with UTC Timezone offset
  date_string_iso = dt_str.replace("Z", "+00:00")
  aws_date_time = datetime.fromisoformat(date_string_iso)

  return aws_date_time


# ###################################################################################
# Function: generate_accesskey_report
def generate_accesskey_report(lambdaname, iamlogger, iamreport):
  """
  Function: generate_accesskey_report
  Description: Generate the IAM Access Keyl Report and publish non-compliance
    - Fetches IAM credential report
    - Determines if each user's active keys have been rotated in the last ROTATION_THRESHOLD_DAYS
    - Logs and returns non-compliant keys (older than threshold days)
    - Publishes a custom CloudWatch metric with the non-compliant key count
    - Sends an SNS email (via topic) listing non-compliant keys
  Parameters: Logger
  Return: 
  """

  access_keys = []
  user_email = None
  non_compliant_count = None
  report_rows = None
  result = None
  deactivate_access_key = False
  
  try:
    datetime_now = datetime.now(timezone.utc)
    threshold_days = config.ROTATION_THRESHOLD_DAYS

    report_rows = parse_credential_report(lambdaname, iamreport, iamlogger)

    non_compliant_keys = []
    compliant_keys_count = 0
    total_active_keys = 0

    for row in report_rows:
      user = row["user"]

      iamlogger.info(f"{lambdaname}: generate_accesskey_report() Get IAM User: {user}")
      # Skip the root account row if present
      if user == "<root_account>":
        continue

      # Get Email to email person their Keys are over 90 days old:
      user_email = iamfunct.get_iam_user_email_tag_value(lambdaname, user, iamlogger)
      iamlogger.info(f"{lambdaname}: generate_accesskey_report() Get IAM User Email: {user_email}")

      # There are up to 2 access keys per user in the credential report
      access_keys = [1,2]
      for key_index in access_keys:
      
        active_field = f"access_key_{key_index}_active"
        last_rotated_field = f"access_key_{key_index}_last_rotated"
        last_used_field = f"access_key_{key_index}_last_used_date"

        active = genfunc.String2Bool(row[active_field].lower())
        if not active:
          continue

        total_active_keys += 1

        last_rotated_str = row[last_rotated_field]
        if last_rotated_str is None:
          last_rotated_str = "N/A"

        last_used_str = row[last_used_field]
        if last_used_str is None:
          last_used_str = "N/A"
      
        # Parse AWS ISO Dates with UTC ("Zulu") timezone and return a standard ISO Date with UTC Timezone offset
        if "N/A" not in last_rotated_str:
          last_rotated_date = parse_aws_datetime(last_rotated_str, iamlogger)

        if "N/A" not in last_used_str:
          last_used_date = parse_aws_datetime(last_used_str, iamlogger)

        # Get the Access Key ID that matches the last rotated date
        access_key_id = iamfunct.get_acceses_key_id(lambdaname, user, last_rotated_date, iamlogger)

        # if last_rotated_date is None:
        # if "N/A" in last_rotated_str:
        if last_rotated_date is None or "N/A" in last_rotated_str:
          non_compliant_keys.append({
            "user": user,
            "access_key_id": access_key_id,
            "last_rotated": last_rotated_str,
            "last_used": last_used_str,
            "age_days": None,
            "reason": "No rotation date (N/A)",
          })

          continue

        age_days = genfunc.DaysBetween(last_rotated_date, datetime_now)

        if age_days > config.FINAL_ACCESSKEY_AGE_DAYS:
          deactivate_access_key = True

        if age_days > threshold_days:
          if "N/A" not in last_used_str:
            non_compliant_keys.append({
              "user": user,
              "email": user_email,
              "access_key_id": access_key_id,
              "last_rotated": last_rotated_date.isoformat(),
              "last_used": last_used_date.isoformat(),
              "age_days": age_days,
              "deactivate_access_key": deactivate_access_key,
              "reason": f"Key older than {threshold_days} days",
            })
          else:
            non_compliant_keys.append({
              "user": user,
              "email": user_email,
              "access_key_id": access_key_id,
              "last_rotated": last_rotated_date.isoformat(),
              "last_used": "N/A",
              "age_days": age_days,
              "deactivate_access_key": deactivate_access_key,
              "reason": f"Key older than {threshold_days} days",
            })

        else:
          compliant_keys_count += 1

    non_compliant_count = len(non_compliant_keys)

    result = {
      "rotation_threshold_days": threshold_days,
      "report_timestamp_utc": datetime_now.isoformat(),
      "total_active_keys": total_active_keys,
      "compliant_active_keys": compliant_keys_count,
      "non_compliant_key_count": non_compliant_count,
      "non_compliant_keys": non_compliant_keys,
    }

    # Log summary
    iamlogger.info(f"{lambdaname}: generate_accesskey_report() Access key rotation check result: \n {json.dumps(result, indent=2, default=str)}")

    # # Emit CloudWatch metric
    # try:
    #   publish_cloudwatch_metric(non_compliant_count, now, iamlogger)
    # except Exception as e:
    #   iamlogger.error(f"aws-iam-security-report: generate_accesskey_report() - Error publishing CloudWatch metric: {e}")

    # # Send SNS email if needed - if using AWS SNS
    # try:
    #   # Note: To use this set the "SNS_TOPIC_ARN"environment variable in:
    #   # Project: terraform-aws-infrastructure
    #   # Branch: prod
    #   # File: aws-iam-security-report.tf
    #   publish_sns_notification(result, iamlogger)
    # except Exception as e:
    #   iamlogger.error(f"{lambdaname}: generate_accesskey_report() - Error sending SNS notification: {e}")
  
    # Send Emails via O365
    # Send emails to users who have non-compliant keys:
    iamlogger.info(f"{lambdaname}: generate_accesskey_report() Sending Emails for Non-Compliant Keys.")
    email.send_email_notification({lambdaname}, "AccessKey", non_compliant_keys, iamlogger)
  
  except Exception as e:
    iamlogger.error(f"{lambdaname}: generate_accesskey_report() We had some unforseen error Sending Email notification!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])  


  return result


# ###################################################################################
# Function: generate_password_report
def generate_password_report(lambdaname, iamlogger, iamreport):
  """
  Function: generate_password_report
  Description: Generate the IAM Access Key Report and publish non-compliance
    - Fetches IAM credential report
  Parameters: Logger
  Return: 
  """

  # Initialize so we don't get errors: local variable XXX referenced before assignment
  report_rows = None
  stale_users = []
  user = None
  user_email = None
  datetime_now = None
  password_last_changed = None
  max_age = None
  final_age = None
  last_changed_dt = None
  age = None
  revoke_console_login = False


  try:
    datetime_now = datetime.now(timezone.utc)
    max_age = timedelta(days=config.MAX_PASSWORD_AGE_DAYS)
    final_age = timedelta(days=config.FINAL_PASSWORD_AGE_DAYS)

    report_rows = parse_credential_report(lambdaname, iamreport, iamlogger)
    
    for row in report_rows:
      iamlogger.info(f"{lambdaname}: generate_password_report() ********************************************************************************")
      iamlogger.info(f"{lambdaname}: generate_password_report() Get User From Report:")
      iamlogger.info(f"{lambdaname}: generate_password_report() Get Row: {row}")

      user = row["user"]
      iamlogger.info(f"{lambdaname}: generate_password_report() Get IAM User: {user}")
      
      # Only care about IAM users, ignore the root account line
      if user == "<root_account>":
        iamlogger.info(f"{lambdaname}: generate_password_report() Root Account Skipping.")
        continue

      # Get Email to email person their Keys are over 90 days old:
      user_email = iamfunct.get_iam_user_email_tag_value(lambdaname, user, iamlogger)
      iamlogger.info(f"{lambdaname}: generate_password_report() Get IAM User Email: {user_email}")

      # Check if the user has a password enabled
      password_enabled = genfunc.String2Bool(row["password_enabled"].lower())
      iamlogger.info(f"{lambdaname}: generate_password_report() Get Password Enabled: {password_enabled}")
      if not password_enabled:
        continue

      password_last_changed = row["password_last_changed"]
      iamlogger.info(f"{lambdaname}: generate_password_report() Get Password Last Changed: {password_last_changed}")

      # Some users may have "N/A" or empty password_last_changed
      iamlogger.info(f"{lambdaname}: generate_password_report() Checking if User {user} may have N/A or empty password_last_changed")
      if password_last_changed is None or "N/A" in password_last_changed:
        iamlogger.info(f"{lambdaname}: generate_password_report() User {user} may have N/A or empty password_last_changed")
        # Treat as stale since it's unknown / never rotated
        stale_users.append(
          {
            "user": user,
            "email": user_email,
            "arn": row["arn"],
            "password_last_changed": password_last_changed,
            "reason": "Password last changed date is missing or N/A",
          }
        )
        continue

      iamlogger.info(f"{lambdaname}: generate_password_report() Getting Last Changed Date.")
      try:
        # Example format: 2024-01-15T12:34:56+00:00
        iamlogger.info(f"{lambdaname}: generate_password_report() Getting Password Last Changed: {password_last_changed}")
        last_changed_dt = datetime.fromisoformat(password_last_changed)
        iamlogger.info(f"{lambdaname}: generate_password_report() Get Last Changed Date: {last_changed_dt}")
      except Exception as e:
        if isinstance(e, ValueError):
          # If parsing fails, consider it stale as a safe default
          stale_users.append(
            {
              "user": user,
              "email": user_email,
              "arn": row["arn"],
              "password_last_changed": password_last_changed,
              "reason": "Unable to parse password_last_changed date",
            }
          )
          # continue
        else:
          iamlogger.error(f"{lambdaname}: generate_password_report() Get Last Changed Date had some unforseen error!")
          iamlogger.error("Exception Information= ")
          iamlogger.error(str(e))
          iamlogger.error(sys.exc_info()[0])
          iamlogger.error(sys.exc_info()[1])
          iamlogger.error(sys.exc_info()[2])  

      age = datetime_now - last_changed_dt
      iamlogger.info(f"{lambdaname}: generate_password_report() Get Password Age: {age} Max Age: {max_age}")
      
      if age >= final_age:
        revoke_console_login = True
      
      if age > max_age:
       stale_users.append(
        {
          "user": user,
          "email": user_email,
          "arn": row["arn"],
          "password_last_changed": password_last_changed,
          "password_age_days": age.days,
          "revoke_console_login": revoke_console_login,
          "reason": f"Password older than {config.MAX_PASSWORD_AGE_DAYS} days",
        }
      )

    # Log them for CloudWatch
    if stale_users:      
      iamlogger.info(f"{lambdaname}: generate_password_report() Found {len(stale_users)} IAM users with stale passwords (> {config.MAX_PASSWORD_AGE_DAYS} days).")
      iamlogger.info(f"{lambdaname}: generate_password_report() Sending Emails for IAM users with stale passwords (> {config.MAX_PASSWORD_AGE_DAYS} days).")
      # Send Emails via O365
      # Send emails to users who have stale passwords:
      email.send_email_notification({lambdaname}, "Password", stale_users, iamlogger)
    else:
      iamlogger.info(f"{lambdaname}: generate_password_report() No IAM users with passwords older than {config.MAX_PASSWORD_AGE_DAYS} days.")

  except Exception as e:
    iamlogger.error(f"{lambdaname}: generate_password_report() We had some unforseen error Sending Email notification!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])  

  return stale_users

# ###################################################################################
# Function: publish_cloudwatch_metric
def publish_cloudwatch_metric(lambdaname, non_compliant_count: int, timestamp: datetime, iamlogger):
  """
  Function: publish_cloudwatch_metric
  Description: Publish the number of non-compliant access keys to CloudWatch as a custom metric.
  Parameters: int (Non-Compliant count)
              timestamp (Date/Time)
              Logger
  Return: None
  """
  
  try:
    account_id = sts_client.get_caller_identity()["Account"]

  except Exception as e:
    iamlogger.erro(f"{lambdaname}: publish_cloudwatch_metric() - Failed to get AWS account ID for metric dimension: {e}")
    account_id = "Unknown"
    if send_slack_notify:
      slacktools.notify_slack("{0} Lambda", "aws-iam-security-report Lambda - publish_cloudwatch_metric() Failed to get AWS account ID for metric dimension: {1} ".format(lambdaname, e), '')

  region = os.getenv("REGION_NAME", "us-east-1")

  metric_data = [
    {
      "MetricName": config.METRIC_NAME_NON_COMPLIANT,
      "Timestamp": timestamp,
      "Value": non_compliant_count,
      "Unit": "Count",
      "Dimensions": [
        {"Name": "AccountId", "Value": account_id},
        {"Name": "Region", "Value": region},
      ],
    }
  ]

  iamlogger.info(f"{lambdaname}: publish_cloudwatch_metric() - Publishing metric {config.METRIC_NAMESPACE}/{config.METRIC_NAME_NON_COMPLIANT} with value {non_compliant_count}")

  response = cloudwatch_client.put_metric_data(Namespace=config.METRIC_NAMESPACE, MetricData=metric_data,)

  iamlogger.info(f"{lambdaname}: publish_cloudwatch_metric() - CloudWatch put_metric_data response: {response}")


# ###################################################################################
# Function: format_sns_message_access_keys
def format_sns_message_access_keys(lambdaname, result: dict, iamlogger) -> str:
  """
  Function: format_sns_message_access_keys
  Description: Build a human-readable SNS message body with summary + non-compliant details.
  Parameters: dict
              Logger
  Return: message
  """

  lines = []

  lines.append("IAM Access Key Rotation Report")
  lines.append("-" * 40)
  lines.append(f"Report Timestamp (UTC): {result['report_timestamp_utc']}")
  lines.append(f"Rotation threshold days: {result['rotation_threshold_days']}")
  lines.append(f"Total active keys: {result['total_active_keys']}")
  lines.append(f"Compliant active keys: {result['compliant_active_keys']}")
  lines.append(f"Non-compliant key count: {result['non_compliant_key_count']}")
  lines.append("")

  if result["non_compliant_key_count"] > 0:
    lines.append("Non-compliant keys:")
    for k in result["non_compliant_keys"]:
      lines.append(
      f"- User: {k['user']}, "
      f"Email: {k['email']}, "
      f"AccessKeyId: {k['access_key_id']}, "
      f"LastRotated: {k['last_rotated']}, "
      f"LastUse: {k['last_used']}, "
      f"AgeDays: {k['age_days']}, "
      f"Reason: {k['reason']}"
      )

  else:
    lines.append("No non-compliant keys detected 🎉")

  iamlogger.info(f"{lambdaname}: format_sns_message_access_keys() - SNS Message:")
  iamlogger.info({"\n".join(lines)})

  return "\n".join(lines)


# ###################################################################################
# Function: publish_sns_notification_access_keys
def publish_sns_notification_access_keys(lambdaname, result: dict, iamlogger):
  """
  Function: publish_sns_notification
  Description: Publish the report to SNS if SNS_TOPIC_ARN is configured and there are non-compliant keys.
  Parameters: dict
              Logger
  Return: message
  """

# Pre-initializations
  non_compliant_count = None
  subject = None
  message = None
  response = None
  
  if not config.SNS_TOPIC_ARN:
    iamlogger.info(f"{lambdaname}: publish_sns_notification_access_keys() - SNS_TOPIC_ARN not set; skipping SNS notification.")
    return

  non_compliant_count = result["non_compliant_key_count"]
  
  if non_compliant_count == 0:
    iamlogger.info(f"{lambdaname}: publish_sns_notification_access_keys() - No non-compliant keys; skipping SNS notification.")
    return

  try:

    subject = f"[ALERT] {non_compliant_count} IAM access key(s) older than {result['rotation_threshold_days']} days"
    message = format_sns_message_access_keys(lambdaname, result, iamlogger)
  
    # Note: SNS subject max length is 100 chars
    response = sns_client.publish(TopicArn=config.SNS_TOPIC_ARN, Subject=subject[:100], Message=message,)
    iamlogger.info(f"{lambdaname}: publish_sns_notification_access_keys() - SNS publish response: {response}.")

  except Exception as e:
    iamlogger.errorf("{lambdaname}: publish_sns_notification_access_keys() Error publishing SNS notification: {e}.")


