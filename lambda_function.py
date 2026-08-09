# ************************************************************************
# Script: lambda_function.py
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This lambda will call the functions in the
#              aws-iam-security-report Functions.
# Python Version: 3.10.x
#
# References:
# https://github.com/awsdocs/aws-doc-sdk-examples/tree/master/python/example_code/lambda/boto_client_examples
# https://aws-lambda-for-python-developers.readthedocs.io/en/latest/02_event_and_context
#
#
# ************************************************************************

# ---------------------------------------------------------[Imports]------------------------------------------------------


_modules = [
    'ast',
    'boto3',
    'botocore',
    'csv',
    'datetime',
    'errno',
    'io',
    'json',
    'logging',
    'os',
    'sys',
    'time',
     ]

for module in _modules:
  try:
    locals()[module] = __import__(module, {}, {}, [])
  except ImportError:
    print('Error importing %s.' % module)

from datetime import datetime, timezone

from classes.notifyslack import Slack_Tools

# Custom Modules:
from config import aws-iam-security-report as config
from modules import genericfunctions as genfunc
from modules import iamcredentialreportfunctions as iamreportfuncs

# ---------------------------------------------------------[General Initializations]--------------------------------------------------------

# Logging:
global aws-iam-security-reportLogger

# For Info and up logging
config.LogLevel = logging.INFO
# For Debug and up Logging:
# config.LogLevel = logging.DEBUG

global state

# ---------------------------------------------------------[Logigng Initializations]--------------------------------------------------------

# Initialize Logging:
aws-iam-security-reportLogger = genfunc.InitScriptConsoleLogging('aws-iam-security-reportLogger', config.LogLevel)

# ---------------------------------------------------------[Boto3 Initializations]--------------------------------------------------------

# Instantiate Boto3 IAM Client
iam_client = boto3.client("iam")

# Instantiate Boto3 CloudWatch Client
cloudwatch_client = boto3.client("cloudwatch")

# Instantiate Boto3 SNS Client
sns_client = boto3.client("sns")

# ---------------------------------------------------------[Class Initializations]--------------------------------------------------------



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

# ---------------------------------------------------------[Lambda Handler]--------------------------------------------------------

# ###################################################################################
# Function: lambda_handler
def lambda_handler(event, context):
  """
  Function: lambda_handler
  Description: This is the Lambda Entry Point \n
  Parameters: event: Lambda Event (JSON - dict)
        context: Lambda Context
  Return: None
  """

  if event:
    
    aws-iam-security-reportLogger.info('aws-iam-security-report: Incoming event = {0}'.format(event))

    if 'Records' in event:
      aws-iam-security-reportLogger.info('aws-iam-security-report: We got an SQS Message')
      aws-iam-security-reportLogger.info(f'aws-iam-security-report: Event: {event}')

      for record in event['Records']:
        payload = record["body"]
        aws-iam-security-reportLogger.info('aws-iam-security-report: SQS Body: {0}'.format(str(payload)))
        event = ast.literal_eval(payload)

    # Get the EvenType (Lambda Function to call)
    # aws-iam-security-reportLogger.info(f'aws-iam-security-report: Event: {event}')
    # event = ast.literal_eval(event) # Note: Uncomment to test lambda using main()
    eventcall = event['EventType']
    aws-iam-security-reportLogger.info('aws-iam-security-report: Lambda path called: {0}'.format(eventcall))

  # ------------ IAM Functions ------------------------------------------------------------#

  # 1) Perform Generate AWS IAM Security Reports Report Function
  if eventcall == 'generateiamsecurityreports':
    # Call the generateiamsecurityreports Function
    aws-iam-security-reportLogger.info("aws-iam-security-report: generateiamsecurityreports is Done Exeucting")
    iamreportresponse = generateiamsecurityreports(event)
    return iamreportresponse

  
  # ------------ Done Functions ------------------------------------------------------------#

  # 1) Perform the Done Executing Function
  if eventcall == 'doneexecuting':
    # Call the Done Executing State Machine Function
    aws-iam-security-reportLogger.info("aws-iam-security-report: Is Done Exeucting")
    doneExecuting(event, context)

# ---------------------------------------------------------[Functions]--------------------------------------------------------

# ###################################################################################
# Function: generateiamsecurityreports
def generateiamsecurityreports(event):
  """
  Function: generateiamsecurityreports
  Description: Generate the IAM Credential Report and publish non-compliance
    - Fetches IAM credential report
    - Runs generation of Access Keys older than 90 days and emails user.
    - Runs generation of passwords older than 90 days and emails user.
  Parameters: Lambda event
  Return: boolean
  """
  
  result = False
  
  try:
    
    # Generate the IAM Credential Report
    iamreport = iamreportfuncs.generate_iam_credential_report("aws-iam-security-report", aws-iam-security-reportLogger)
  
    # Generate the Access Key Report and Email users whoes Access Key is over 90 days old
    acccesskey_result = iamreportfuncs.generate_accesskey_report("aws-iam-security-report", aws-iam-security-reportLogger, iamreport)
  
    # Generate the Password Report and Email users whoes Password is over 90 days old
    pw_result = iamreportfuncs.generate_password_report("aws-iam-security-report", aws-iam-security-reportLogger, iamreport)
    
    # No errors
    result = True
  
  except Exception as e:
    result = False # We had an error
    aws-iam-security-reportLogger.error(f"aws-iam-security-report: generateiamsecurityreports() We had some unforseen error!")
    aws-iam-security-reportLogger.error("Exception Information= ")
    aws-iam-security-reportLogger.error(str(e))
    aws-iam-security-reportLogger.error(sys.exc_info()[0])
    aws-iam-security-reportLogger.error(sys.exc_info()[1])
    aws-iam-security-reportLogger.error(sys.exc_info()[2])  


  doneExecuting()

  return result

# ###################################################################################
# Function: doneexecuting
def doneExecuting():
  """
  Function: doneExecuting
  Description: Send Slack Notification that the AS IAM Security Report Lambda is done
  Parameters: None
  Return: None
  """

  aws-iam-security-reportLogger.info("aws-iam-security-report: Starting doneexecuting")

  try:
    aws-iam-security-reportLogger.info("aws-iam-security-report: The AWS IAM Security Reports Process has Completed Successfully at {0}".format(genfunc.GetCurrentDateTime()))

    if send_slack_notify:
      slacktools.notify_slack('aws-iam-security-report Lambda', 'The AWS IAM Security Reports Process has Completed Successfully at {0}.'.format(genfunc.GetCurrentDateTime()), '')

  except Exception as e:
    aws-iam-security-reportLogger.error("aws-iam-security-report: doneexecuting() We had some unforseen error!")
    aws-iam-security-reportLogger.error("Exception Information= ")
    aws-iam-security-reportLogger.error(str(e))
    aws-iam-security-reportLogger.error(sys.exc_info()[0])
    aws-iam-security-reportLogger.error(sys.exc_info()[1])
    aws-iam-security-reportLogger.error(sys.exc_info()[2])
    if send_slack_notify:
      slacktools.notify_slack("aws-iam-security-report Lambda", "aws-iam-security-report Lambda - doneexecuting() had an unforseen Error: {0} \n {1}".format(sys.exc_info()[0], sys.exc_info()[1]), '')

  return

#-----------------------------------------------------------[Execution]------------------------------------------------------------

# ************************************
# Main Script Execution
# ************************************

# Note: Below is strickly for running from a command line call:
# Will only run if this file is called as primary file 
if __name__ == '__main__':
        
  print('Starting aws-iam-security-report script.')
  
  try:
    # Initialize Logging:
    aws-iam-security-reportLogger = genfunc.InitScriptConsoleLogging('aws-iam-security-reportLogger', config.LogLevel)

    # Initialize HasError
    config.HasError = False

    # Proccess Parameters
    # ProcessParams(sys.argv)

    # Paremeters:  
    event = '{"EventType": "generateiamsecurityreports"}'
    context = None

    aws-iam-security-reportLogger.info(f"aws-iam-security-report: Calling: lambda_handler({event}, {context})")
    lambda_handler(event, context)

  except Exception as e:
    aws-iam-security-reportLogger.info("aws-iam-security-report script Ended at " + genfunc.GetCurrentDateTime() + ".")
    aws-iam-security-reportLogger.error("Execution failed.")
    aws-iam-security-reportLogger.error("Exception Information = ")
    aws-iam-security-reportLogger.error(sys.exc_info()[0])
    aws-iam-security-reportLogger.error(sys.exc_info()[1])
    aws-iam-security-reportLogger.error(sys.exc_info()[2])
    aws-iam-security-reportLogger.error("")
    aws-iam-security-reportLogger.error("lambda_function.py completed unsuccessfully at " + genfunc.GetCurrentDateTime() + ".")
    config.HasError = True
    sys.exit(1)


  if not config.HasError:
    # All Went well - exiting!
    aws-iam-security-reportLogger.info("aws-iam-security-report script Ended at " + genfunc.GetCurrentDateTime() + ".")
    aws-iam-security-reportLogger.info("")
    aws-iam-security-reportLogger.info("lambda_function.py completed successfully at " + genfunc.GetCurrentDateTime() + ".")
    aws-iam-security-reportLogger.info("")
    aws-iam-security-reportLogger.info("========================================================")
    aws-iam-security-reportLogger.info("")
    config.HasError = False
    sys.exit(0)

