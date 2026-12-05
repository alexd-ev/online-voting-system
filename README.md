# Online Voting System
## Overview
My online voting system written in vanilla JavaScript. It is a static frontend web application showcasing deployment to AWS S3 calling the AWS API Gateway API, and Python backend with AWS DynamoDB and AWS Lambda. The app simply stores the number of votes for the most supported programming languages. It renders a live updated chart for each.

## Web Page
![Online Voting System Web Page](images/online-voting-system-web-page.png)

## Solution Architecture
![Solution Architecture](images/solution-architecture.png)

## Technical Specification
### DynamoDB
Create a DynamoDB table with the items. This can be done manually through the AWS Management Console or via a Python script. If done manually, name it 'voting_table' and give a partition key of 'id' (String). Create the eight items from the `candidates` list in [`create_table_with_items.py:10`](scripts/create_table_with_items.py#L10) with number attribute 'count' and set them all to 0. Otherwise [Python](https://www.python.org/about/) and the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) is required. Then can create a virtual environment with the boto3 library and activate, then run via IDE (edit the below first) or create a virtual environment by running this command a terminal:
#### macOS/Linux/WSL
```bash
python3 -m venv .venv
```
Activate it:
```bash
source .venv/bin/activate
```
#### Windows
```bash
python -m venv .venv
```
Activate it:
```bash
.venv/Scripts/Activate
```
#### Both
Install the boto3 AWS interfacing library:
```bash
pip install -r requirements.txt
```
Authenticate with AWS:
```bash
aws login
```
Before running script, edit the AWS region in [`create_table_with_items.py:5`](scripts/create_table_with_items.py#L5), then run the DynamoDB script:
```bash
python scripts/create_table_with_items.py
```

### Lambda
Create a lambda function. Give it a name, and choose the latest supported Python version as the runtime. In additional custom settings, create a custom execution role, and replace the additional policy JSON with this, replacing the table ARN with the created table's ARN found in the console:
```json
{
	"Version": "2012-10-17",
	"Statement": [
		{
			"Sid": "Statement1",
			"Effect": "Allow",
			"Action": [
                "dynamodb:GetItem",
                "dynamodb:PutItem",
                "dynamodb:UpdateItem"
            ],
			"Resource": [
                "<your_table_arn>"
            ]
		}
	]
}
```
These custom DynamoDB actions are needed as the Lambda function will need to interact with the database. Now replace the function code with [`voting_system_lambda.py`](voting_system_lambda.py). Deploy the function.

### API Gateway
Create a new API Gateway trigger in the lambda function. Choose REST API and open for security. Open is okay here as the web application contains no sensitive information, but if it were to, an IAM key would need to be configured. Go to the created API Gateway. And under 'Resources', delete the 'ANY' method. Then create a 'POST' method, so the API can receive the JSON body from the client web app and select the created function name, so the API triggers the appropriate lambda handler. Next under '/voting-system' enable POST Cross-Origin Resource Sharing (CORS), so the app can interact with the created resources. The 'OPTIONS' is automatically created to fulfil pre-flight handshakes. Now can deploy API with a new stage name.

### S3
Before uploading the static frontend, paste the first API endpoint URL from the Lambda function API Gateway trigger covering the two created methods in [`script.js:13`](script.js#L13). Create a S3 bucket. Again can be done manually through the AWS Console or via a Python script. If done manually, name it with the account regional namespace. Unblock all public access for the bucket policy. Once bucket is created, under 'Permissions' add this bucket policy, copying the bucket ARN under 'Buckets':
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "<your_bucket_arn>"
        }
    ]
}
```
This policy is needed to allow the browser to view the [`script.js`](script.js) file, so [`index.html`](index.html) can pull the script. Under 'Objects' can upload the [`index.html`](index.html) and [`index.html`](index.html) files. Finally open 'index.html'. If done via Python, before running the script, edit the AWS region in [`create_bucket_with_objects.py:7`](scripts/create_bucket_with_objects.py#L8) and the AWS account ID and region in [`create_bucket_with_objects.py:8`](scripts/create_bucket_with_objects.py#L9) for the bucket name, then run the S3 script:
```bash
python scripts/create_bucket_with_objects.py
```

Because CORS was configured with *, any website can send requests to the created API. While this is okay as there is no sensitive data, browsers enforce restrictions on cross-origin requests that include credentials such as authentication headers. If the server responds with `Access-Control-Allow-Origin: *`, the browser will block requests that include credentials. For good practice it is best to specify the explicit hosted S3 frontend as the only allowed origin. This needs to be updated in Lambda and API Gateway to reflect the change. Replace * in [`voting_system_lambda.py:9`](voting_system_lambda.py#L9) to the object URL under 'index.html' without the '/index.html' suffix and again for the API under '/voting-system' enable CORS with 'OPTIONS' and 'POST' with the same object URL under 'index.html' without the '/index.html' suffix.


## Libraries
* `jsdelivr`:
    * `bootstrap.min.css` (User interface styling)
    * `bootstrap.bundle.min.js` (User interface positioning and layout interaction)
    * `chart.umd.min.js` (Chart.js rendering)
* `boto3` (AWS Python SDK interfacing)

## Project Structure
```
online-voting-system/
├── .venv/                                  - Local Python virtual environment
├── images/
│   └── *.png                               - Documentation images
├── scripts/
│   ├── create_bucket_with_objects.py       - S3 bucket creation with file uploads
│   └── create_table_with_items.py          - DynamoDB table creation with id and count pairs
├── LICENSE                                 - GPL-3.0 licence
├── README.md                               - Documentation
├── index.html                              - User interface markup
├── requirements.txt                        - Python pip required project packages
├── script.js                               - API interfacing and chart rendering
└── voting_system_lambda.py                 - Lambda function with request handlers
```

# Author
`alexd-ev` (Alex Davidson)

Copyright Alex Davidson (c) 2026
