# ###################################################################################
# Script/module: modules\o365email.py
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This is a module of Microsoft O365 Email functions
# Python Version: 3.10.x
#
#
# ###################################################################################

#---------------------------------------------------------[Imports]------------------------------------------------------

import asyncio
import azure.identity
import microsoftgraph.client
import csv
import datetime
import io
import json
import sys
import time

from datetime import datetime, timezone, timedelta

from msgraph import GraphServiceClient
from msgraph.generated.models.message import Message
from msgraph.generated.models.item_body import ItemBody
from msgraph.generated.models.body_type import BodyType
from msgraph.generated.models.recipient import Recipient
from msgraph.generated.models.email_address import EmailAddress
from msgraph.generated.users.item.send_mail.send_mail_post_request_body import SendMailPostRequestBody
from azure.identity.aio import ClientSecretCredential


from classes.notifyslack import Slack_Tools

from config import awsiamsecurityreport as config
# from modules import genericfunctions as genfunc
# from modules import iamfunctions as iamfunct
from modules import secretsmanager as secretsman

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

# N/A

# ---------------------------------------------------------[Functions]----------------------------------------------------

# ------------------- Secrets Manager Functions ------------------------------------------------

# ###################################################################################
# Function: getsecret
def getsecret(lambdaname, secret_to_get, iamlogger):
  """
  Function: getsecret
  Description: Get A Secret from Secrets Manager
  Parameters: secret_to_get
              iamlogger
  Return: Last Execution Date/Time
  """

  iamlogger.info(f"{lambdaname}: Starting getsecret")

  # Pre initiializations
  credentials = None

  try:
    iamlogger.info(f"{lambdaname}: getsecret() Attempting to get Secret: {secret_to_get}")
    credentials = secretsman.get_secret(secret_to_get, iamlogger)

  except Exception as e:
    iamlogger.error("{lambdaname}: getsecret() We had some unforseen error!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
    if send_slack_notify:
      slacktools.notify_slack("{lambdaname} Lambda", "{lambdaname} Lambda - getsecret() had an unforseen Error: {1} \n {2}".formatlambdaname, (sys.exc_info()[0], sys.exc_info()[1]), '')

  return credentials

# ------------------- O365 Email Functions ------------------------------------------------

# ###################################################################################
# Function: send_email_notification
def send_email_notification(lambdaname, email_type, non_compliant_items: list, iamlogger):
  """
  Function: send_email_notification
  Description: Send email notifications to user that their AWS Access Key or Password is over 90 Days old
  Parameters: lambdaname
              email_type
              list
              Logger
  Return: message
  """
  
  # Pre-initializations
  user_email = None
  
  try:
    # Send Emails via O365
    # Send emails to users who have non-compliant keys:
    for key in non_compliant_items:  
      user_email = key.get("email", "N/A")
      if "None" not in user_email:
        if "AccessKey" in email_type:
          asyncio.run(send_o365_email_accesskey(lambdaname, key, iamlogger))
        elif "Password" in email_type:
          asyncio.run(send_o365_email_pw(lambdaname, key, iamlogger))

  except Exception as e:
    iamlogger.error(f"{lambdaname}: send_email_notification() We had some unforseen error Sending Email notification!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])

# ###################################################################################
# Function: send_o365_email_accesskey
async def send_o365_email_accesskey(lambdaname, non_compliant_key: list, iamlogger):
  """
  Function: send_o365_email_accesskey
  Description: Send email to user notifying them their access key is over 90 days old
  Parameters: list
              Logger
  Return: Email response
  """
  
  # Pre-initialization
  user_email = None
  key_to_rotate = None
  creds = None
  message = None
  SaveToSentItems = None
  message_body = None
  deactivate_access_key = False
  
  try:

    user = non_compliant_key.get("user", "N/A")
    user_email = non_compliant_key.get("email", "N/A")
    key_to_rotate = non_compliant_key.get("access_key_id", "N/A")
    deactivate_access_key = non_compliant_key.get("deactivate_access_key", False)
  
    # Send Emails via O365
    # Send emails to users who have non-compliant keys:

    creds = getsecret(lambdaname, config.ENTRA_SECRET, iamlogger)

    credentials = ClientSecretCredential(tenant_id=creds.get("Tenant_Id"), client_id=creds.get("Application_Client_Id"), client_secret=creds.get("Client_Secret"))
    client = GraphServiceClient(credentials, config.SCOPES)

    # Send email as any user/mailbox your app has permission to
    iamlogger.info(f"{lambdaname}: send_o365_email_accesskey() - Sending Email: From: {config.CC_RECIPIENTS} To: {user_email} CC: {config.CC_RECIPIENTS} Non-compliant key: \n {non_compliant_key}.")

    if not deactivate_access_key:
      message_body=f"{user} your IAM Access Key ({key_to_rotate}) is >90 Days Old. Please create a new Access Key and delete the old one. If you have not changed your Access Key in 120 days, your Access Key will be deleted."
    else:
      message_body=f"{user} your IAM Access Key ({key_to_rotate}) is now 120+ days old and your Access Key will be deactivated. Please create a new Access Key and delete the old deactivated one."

    # Build the message object
    message = Message(
      subject="[Immediate action required!] Your IAM Access Key >90 Days Old!",
      body=ItemBody(
        content_type="Text",  # Or "HTML" if you want rich formatting
        content=f"{message_body}"
      ),
      to_recipients=[
        Recipient(email_address=EmailAddress(address=user_email))
      ],
      cc_recipients=[
        Recipient(email_address=EmailAddress(address=config.CC_RECIPIENTS)) # Single email; extend list if multiple
      ]
    )
    
    iamlogger.info(f"{lambdaname}: send_o365_email_accesskey() - Sending Non-Compliant Access Key Email to {user} ({user_email})")
    SaveToSentItems = False
    request_body = SendMailPostRequestBody(message=message, save_to_sent_items=SaveToSentItems,)

    await client.users.by_user_id(config.SENDER_UPN).send_mail.post(body=request_body,)
    
    iamlogger.info(f"{lambdaname}: send_o365_email_accesskey() -  Non-Compliant Access Key Email Sent to user {user} ({user_email}).")

  except Exception as e:
    iamlogger.error("{lambdaname}: send_o365_email_accesskey() We had some unforseen error Sending Email notification!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])


# ###################################################################################
# Function: send_o365_email_pw
async def send_o365_email_pw(lambdaname, non_compliant_pw: list, iamlogger):
  """
  Function: send_o365_email_pw
  Description: Send email to user notifying them their password is over 90 days old
  Parameters: list
              Logger
  Return: Email response
  """
  
  # Pre-initialization
  user_email = None
  creds = None
  message = None
  SaveToSentItems = None
  message_body = None
  
  try:

    user = non_compliant_pw.get("user", "N/A")
    user_email = non_compliant_pw.get("email", "N/A")
    revoke_console_login = non_compliant_pw.get("revoke_console_login", False)
  
    # Send Emails via O365
    # Send emails to users who have non-compliant passwords:
    creds = getsecret(lambdaname, config.ENTRA_SECRET, iamlogger)

    credentials = ClientSecretCredential(tenant_id=creds.get("Tenant_Id"), client_id=creds.get("Application_Client_Id"), client_secret=creds.get("Client_Secret"))
    client = GraphServiceClient(credentials, config.SCOPES)

    # Send email as any user/mailbox your app has permission to
    iamlogger.info(f"{lambdaname}: send_o365_email_pw() - Sending Email: From: {config.CC_RECIPIENTS} To: {user_email} CC: {config.CC_RECIPIENTS}.")

    if not revoke_console_login:
      message_body=f"{user} your IAM Password is >90 Days Old. Please change your password. If you do not change your password in 120 days, your console access will be revoked."
    else:
      message_body=f"{user} your Password is now 120+ days old and your AWS console access will be revoked. If you wish to have AWQS Console access again you will need to request it."

    # Build the message object
    message = Message(
      subject="[Immediate action required!] Your IAM Password >90 Days Old!",
      body=ItemBody(
        content_type="Text",  # Or "HTML" if you want rich formatting
        content=f"{message_body}"
      ),
      to_recipients=[
        Recipient(email_address=EmailAddress(address=user_email))
      ],
      cc_recipients=[
        Recipient(email_address=EmailAddress(address=config.CC_RECIPIENTS)) # Single email; extend list if multiple
      ]
    )
    
    iamlogger.info(f"{lambdaname}: send_o365_email_pw() - Sending Non-Compliant Passwords Email to {user} ({user_email})")
    SaveToSentItems = False
    request_body = SendMailPostRequestBody(message=message, save_to_sent_items=SaveToSentItems,)

    await client.users.by_user_id(config.SENDER_UPN).send_mail.post(body=request_body,)
    
    iamlogger.info(f"{lambdaname}: send_o365_email_pw() -  Non-Compliant Passwords Email Sent to user {user} ({user_email}).")

  except Exception as e:
    iamlogger.error("{lambdaname}: send_o365_email_pw() We had some unforseen error Sending Email notification!")
    iamlogger.error("Exception Information= ")
    iamlogger.error(str(e))
    iamlogger.error(sys.exc_info()[0])
    iamlogger.error(sys.exc_info()[1])
    iamlogger.error(sys.exc_info()[2])
