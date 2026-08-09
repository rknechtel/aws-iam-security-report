
# ************************************************************************
# Script: notifyslack.py
# Author: Richard Knechtel
# Date: 06/08/2021
# Description: This Module contains a Class that contains Slack Functions.
# Python Version: 3.8.x
#
# Note: Requires boto3:
# Install with: sudo pip install boto3
#
#************************************************************************

# *********************************************************************
# Note: 
# Replace: 123456789012
# With your AWS Account Number
# *********************************************************************

#---------------------------------------------------------[Imports]------------------------------------------------------

_modules = [
            'boto3',
            'botocore',
            'datetime',
            'errno',
            'json',
            'logging',
            'os',
            'sys',
           ]

for module in _modules:
  try:
    locals()[module] = __import__(module, {}, {}, [])
  except ImportError:
    print('Error importing %s.' % module)

# Custom Modules:
from modules import genericfunctions as genfunc

#---------------------------------------------------------[Class]--------------------------------------------------------

# ###################################################################################
# Class:  Slack_Tools
class Slack_Tools:
  """
  Class:  Slack_Tools
  Description: This is a python class of Slack Functions
  
  Example usage:
    from notifyslack import Slack_Tools \n
    slacktools = SlackTools()  \n
  
  """
    
  # ###################################################################################
  # Function: __init__
  def __init__(self, environment):
    """
    Function: __init__
    Description: This is the notifyslack iniitializaion \n
    Parameters: self: Slack_Tools class
                environment: environment to send notification to. Must be one of: dev|qa|staging|prod
    Return: None
    """

    # Logging:
    # For Info and up logging
    # LogLevel = logging.INFO
    # For Debug and up Logging:
    LogLevel = logging.DEBUG
    
    # Initialize Logging:
    global SlackToolsLogger
    SlackToolsLogger = genfunc.InitScriptConsoleLogging(__name__, LogLevel)

    slacktools_client = boto3.client('lambda')
    self.slacktools_client = slacktools_client
  
    global topic_arn
    global function_name
 
    if environment is None:
      raise ValueError("parameter Environment Can not be null")
      
    if environment == 'dev-1':
      # #aws-dev-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:dev-1-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_dev-1'
    elif environment == 'dev-2':
      # #aws-dev-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:dev-2-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_dev-2'
    elif environment == 'dev-3':
      # #aws-dev-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:dev-3-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_dev-3'
    elif environment == 'dev-4':
      # #aws-dev-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:dev-3-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_dev-3'
    elif environment == 'qa':
      # #aws-qa-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:qa-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_qa'
    elif environment == 'staging':
      # #aws-staging-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:staging-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_staging'
    elif environment == 'prod':
      # #aws-production-alerts
      topic_arn = 'arn:aws:sns:us-east-1:123456789012:prod-env-alerts'
      function_name = 'arn:aws:lambda:us-east-1:123456789012:function:notify_slack_prod'
    else:
      raise ValueError("parameter Environment must be one of: dev|qa|staging|prod")

  # ###################################################################################
  # Function: _clear
  def _clear(self):
    """
    Function: _clear
    Description: Clears the object of it's instance data.
    Parameters: self: Slack_Tools class
    Return: None
    """

    self.slacktools_client = None

  # ###################################################################################
  # Function: notify_slack
  #
  def notify_slack(self, subject_name, subject_message, topic_arn):
    """
    Function: notify_slack
    Description: Sends a Notification to Slack
    Parameters: self: Slack_Tools class 
                subject_name: The name to put in the subject key  
                subject_message: The actual message to send  
                topic_arn: The ARN ofthe SNS Topic
    Return: response (dict)
    """

    response = None # Default until we populate

    try:

      SlackToolsLogger.info('notify_slack - parameters passed: {0} {1} {2}'.format(subject_name, subject_message, topic_arn))
            
      if subject_name is None:
        raise ValueError("parameter Subject Name Can not be null")
      
      if subject_message is None:
        raise ValueError("parameter Subject Messaage Can not be null")

      request = {"Records":[{"Sns":{"Subject":"{0}".format(subject_name), "Message":"{0}".format(subject_message), "TopicArn":"{0}".format(topic_arn)}}]}
      SlackToolsLogger.info('request: {0}'.format(request))
      response = self.slacktools_client.invoke(FunctionName=function_name, InvocationType='RequestResponse', Payload=json.dumps(request))
      
      # For Debugging slacktools
      if SlackToolsLogger.isEnabledFor(logging.DEBUG):
        SlackToolsLogger.debug('Response: {0}'.format(str(response)))
      
    except botocore.exceptions.ClientError as ce:
      SlackToolsLogger.error('The SlackTools notify_slack() had an error. See the Error Code and Message for details.')
      SlackToolsLogger.error('SlackTools - ClientError: notify_slack().')
      SlackToolsLogger.error('Error Code: {0}'.format(ce.response['Error']['Code']))
      SlackToolsLogger.error('Error Message: {0}'.format(ce.response['Error']['Message']))
      raise Exception('SlackTools: notify_slack() Had some sort of error with slack lambda Client.')
        
    except Exception as e:
      SlackToolsLogger.error('We had some unforseen error!')
      SlackToolsLogger.error('Exception Information= ')
      SlackToolsLogger.error(str(e))
      SlackToolsLogger.error(sys.exc_info()[0])
      SlackToolsLogger.error(sys.exc_info()[1])
      SlackToolsLogger.error(sys.exc_info()[2])

    return response
  