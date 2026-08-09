# ###################################################################################
# Script/module: modules\secretsmanager.py
# Author: Richard Knechtel
# Date: 07/20/2021
# Description: This is a module of AWS Secrets manager functions
# Python Version: 3.8.x
#
#
# ###################################################################################

#---------------------------------------------------------[Imports]------------------------------------------------------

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

from datetime import datetime, timezone, timedelta
from botocore.exceptions import ClientError

# Custom Modules:
from config import awsiamsecurityreport as config


#---------------------------------------------------------[General Initializations]--------------------------------------------------------

endpoint_url = config.SecretsManagerUrl
region_name = config.Region
secret = ""
  
#---------------------------------------------------------[Boto3 Initializations]--------------------------------------------------------
  
session = boto3.session.Session()
client = session.client(service_name='secretsmanager', region_name=region_name, endpoint_url=endpoint_url)

# ---------------------------------------------------------[Functions]----------------------------------------------------

# ###################################################################################
# Function: get_secret
def get_secret(secretname, MyLogger):
  """
  Function: get_secret
  Description:  Will retrieve a secret from AWS Secrets manager
  Parameters: secretname - Name of the Secret
              MyLogger - Logger for logging
  Returns: Secret
  Exmaple Usage:
  get_secret("MySecret", MyClassLogger)
  """
  
  # Initializations
  secret = None
  secret_value = None
  
  try:
    
    MyLogger.info(f'secretsmanager: get_secret() - Getting Secret: {secretname}')
    secret_value_response = client.get_secret_value(SecretId=secretname)
    
    # Decrypted secret using the associated KMS CMK
    # Depending on whether the secret was a string or binary, one of these fields will be populated
    if 'SecretString' in secret_value_response:
      secret_value = secret_value_response['SecretString']
      secret = json.loads(secret_value)
    else:
      binary_secret_data = secret_value_response['SecretBinary']
      # What do we want to do here?
        
  except ClientError as ce:
    if ce.response['Error']['Code'] == 'ResourceNotFoundException':
      MyLogger.error("secretsmanager: get_secret() - The requested secret {0} was not found".format(secretname))
    elif ce.response['Error']['Code'] == 'InvalidRequestException':
      MyLogger.error("secretsmanager: get_secret() - The request was invalid due to:", ce)
    elif ce.response['Error']['Code'] == 'InvalidParameterException':
      MyLogger.error("secretsmanager: get_secret() - The request had invalid params:", ce)
    else:
      MyLogger.error("secretsmanager: get_secret() - Had some other error: {0}".format(ce))

  return secret
