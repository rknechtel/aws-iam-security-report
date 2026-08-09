# Project: aws-iam-security-report

*********************************************************************  
Note: In several files  
Replace: 123456789012  
With your AWS Account Number  
*********************************************************************  
  
**Source Repo Location:**  
[aws-iam-security-report](https://github.com/rknechtel/aws-iam-security-report Lambda Functions')  

**Pyhon Version Used:**  

Python 3.11.13  
~~Python 3.12.4~~  


**Note:**  
This project uses the [Amazon Boto3 Module](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html).  
  
---  

**If using automated AWS Auth script - call this first**  
*For Dev/Test and Production in same AWS Account*  
source scripts/awsauth.sh <TOKEN_CODE>  

**Example:**  
source scripts/awsauth.sh 123456


*For production use with a Cross Account Role*
source scripts/awsswitchrolemfa.sh <ROLE_ARN> <AWS_SESSION_NAME> <TOKEN_CODE>  

**Note:** <TOKEN_CODE> comes from:
Keepass --> <Key Name> --> KeeOtp2 --> Copy TOTP
OR
1Password --> One Time Pasword --> Copy (copies code)  

**Example:**  
source scripts/awsswitchrolemfa.sh arn:aws:iam::123456789012:role/production-admin-cross-account-role aws-session 123456  

---  

## Python Virtual Environment Setup (Linux)  

**Create the Virtual Environment (Example):**  
python3.11 -m venv ~/projects/aws-iam-security-report/v-env  
~~python3.12 -m venv ~/projects/aws-iam-security-report/v-env~~  


**Activate the Virtual Environment (Example):**  
source ~/projects/aws-iam-security-report/v-env/bin/activate  

**Generate Requirements for project:**  
To create requirements.txt:  

1) Setup virtual environment  
2) Install all python packages  
   Example:  
~/projects/aws-iam-security-report/v-env/bin/pip3.11 install <PACKAGE_NAME>  
3) Note: Make sure to upgrade pip  
~/projects/aws-iam-security-report/v-env/bin/pip3.11 install --upgrade pip  
4) run:  
[Path to Virtual Environment Bin Directory]/pip3.10 freeze > requirements.txt  
Example (Linux):  
~/projects/aws-iam-security-report/v-env/bin/pip3.11 freeze > requirements.txt  

**Install the Requirements/Dependancies (Example):**  
~/projects/aws-iam-security-report/v-env/bin/pip3.11 install -r requirements.txt  

**Test Call for testing with main():**  

export ENVIRONMENT=prod
export MAX_PASSWORD_AGE_DAYS=90
export SEND_SLACK_NOTIFY=False
~/projects/aws-iam-security-report/v-env/bin/python3.11 lambda_function.py  


**Note:**  


---  

**The Slack Tools Class (classes/notifyslack.py) has these Functions:**  

- notify_slack_dev
- notify_slack_prod

---  
 

## Lambda Info  

**Lambda Variable:**  
Key: db_function_s3_object_key  
Value(s): 
aws-iam-security-report/PROD/lambda.zip


**dev/prod:**  

**Lambda Name:**  
aws-iam-security-report-prod  

**Function ARN:**  

[arn:aws:lambda:us-east-1:123456789012:function:aws-iam-security-report-prod](https://us-east-1.console.aws.amazon.com/lambda/home?region=us-east-1#/functions/aws-iam-security-report-prod/ 'aws-iam-security-report Lambda Functions')  

---  

## Tests in Lambda Test Tab

**To Do:**


---  

**Lambda Variable:**  
Key: db_function_s3_object_key  
Value(s): 
aws-iam-security-report/PROD/lambda.zip

**Lambda Name:**  
aws-iam-security-report-prod  

**Function ARN:**  

[arn:aws:lambda:us-east-1:123456789012:function:aws-iam-security-report-prod](https://us-east-1.console.aws.amazon.com/lambda/home?region=us-east-1#/functions/aws-iam-security-report-prod/ 'aws-iam-security-report Lambda Functions')  

---  

## Tests in Lambda Test Tab

**To Do:**
  

---  

**Note: Need to Finish this!**

## Resources Created  
