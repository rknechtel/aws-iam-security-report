echo "Install Base dependancies:"
pip install boto3
pip install botocore
pip install datetime
pip install logging
pip install psutil
pip install requests

echo "Install MS dependancies:"
pip install azure-identity
pip install microsoftgraph-python
pip install msgraph-sdk

# Essential Kiota components (only these for HTTP + serialization)
# pip install microsoft-kiota-http        # ← Correct name: HTTP transport (uses httpx under the hood)
# pip install microsoft-kiota-abstractions  # Base abstractions
# pip install microsoft-kiota-serialization-json  # JSON handling (required for Graph payloads)
# pip install microsoft-kiota-serialization-form
# pip install microsoft-kiota-serialization-multipart
# pip install microsoft-kiota-serialization-text

# pip install --no-deps msgraph-sdk
# pip install azure-identity  # For auth (e.g., ClientSecretCredential)

# Optional: If you need text/multipart (e.g., for attachments), add these sparingly
# pip install microsoft-kiota-serialization-text
# pip install microsoft-kiota-serialization-multipart
