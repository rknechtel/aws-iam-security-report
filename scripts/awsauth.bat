
@echo off
setlocal EnableDelayedExpansion
REM *********************************************************************
REM Script: awsauth.bat
REM Author: Richard Knechtel
REM Date: 06/04/2021
REM Description: This will get the AWS STS Session Token and set
REM              necessary environmetn variables.
REM
REM Parameters: MFA Token Code
REM Note: This comes from:
REM 1Password --> Account --> one time password
REM
REM Note: Requires program: jq
REM       Download from:
REM       https://stedolan.github.io/jq/
REM
REM Example Call (batch)
REM awsauth.bat <TOKEN_CODE>
REM
REM
REM *********************************************************************

echo Running as user: %USERNAME%
echo.

set TOKEN_CODE=%1

REM Check if we got ALL parameters
if "!TOKEN_CODE!"=="" goto usage

set PATH=%PATH%;C:\opt\jq
set MFA_SERIAL_NUMBER=""
set STS_CREDS=""

FOR /F "tokens=* usebackq" %%C IN (`aws iam list-mfa-devices ^| jq -r .MFADevices[0].SerialNumber`) DO (
SET MFA_SERIAL_NUMBER=%%C
)
echo "MFA_SERIAL_NUMBER = " %MFA_SERIAL_NUMBER%
echo "TOKEN_CODE = " %TOKEN_CODE%

aws sts get-session-token --serial-number "%MFA_SERIAL_NUMBER%" --token-code "%TOKEN_CODE%" >C:\Temp\awsoutput.json
for /f "Tokens=* Delims=" %%C in (C:\Temp\awsoutput.json) do set STS_CREDS=!STS_CREDS!%%C
echo "STS_CREDS = " %STS_CREDS%
REM del C:\Temp\awsoutput.json

REM This gets value but gives error:
REM echo %STS_CREDS% | jq -r .Credentials.AccessKeyId

REM set AWS_ACCESS_KEY_ID=%(echo %STS_CREDS% | jq -r .Credentials.AccessKeyId)%
REM FOR /F "usebackq Delims=" %%C IN (`jq -r .Credentials.AccessKeyId C:\Temp\awsoutput.json`) DO (
FOR /F "Delims= usebackq" %%C IN (`"echo %STS_CREDS%" ^| jq -r .Credentials.AccessKeyId`) DO (
SET "AWS_ACCESS_KEY_ID=%%C"
echo "AWS_ACCESS_KEY_ID = " %AWS_ACCESS_KEY_ID%
)

exit

REM set AWS_SECRET_ACCESS_KEY=%(echo %STS_CREDS% | jq -r .Credentials.SecretAccessKey)%
FOR /F "tokens=* usebackq" %%C IN (`echo %STS_CREDS% ^| jq -r .Credentials.SecretAccessKey`) DO (
SET "AWS_SECRET_ACCESS_KEY=%%C"
echo "AWS_SECRET_ACCESS_KEY = " %AWS_SECRET_ACCESS_KEY%
)

REM set AWS_SESSION_TOKEN=%(echo %STS_CREDS% | jq -r .Credentials.SessionToken)%
FOR /F "tokens=* usebackq" %%C IN (`echo %STS_CREDS% ^| jq -r .Credentials.SessionToken`) DO (
SET "AWS_SESSION_TOKEN=%%C"
echo "AWS_SESSION_TOKEN = " %AAWS_SESSION_TOKEN%
)


REM Lets get out of here!
goto getoutofhere

:usage
set ERRORNUMBER=1
echo [USAGE]: awsauth.bat arg1
echo arg1 = Token Code (from 1Password --> Account --> one time password) (Example: 123456)
goto getoutofhere


:getoutofhere
Exit /B %ERRORNUMBER%

REM END
