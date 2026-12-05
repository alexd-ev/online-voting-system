import json
import os
import sys
import boto3
from botocore.exceptions import ClientError


REGION = "<your_region>"  # Replace with your AWS region"
BUCKET_NAME = "voting-system-<your_account_id>-<your_region>-an"

# Local files to upload
FILES_TO_UPLOAD = [
    {"local_path": "index.html", "s3_key": "index.html", "content_type": "text/html"},
    {"local_path": "script.js", "s3_key": "script.js", "content_type": "application/javascript"},
]

s3_client = boto3.client("s3", region_name=REGION)


def ensure_bucket_exists():
    try:
        s3_client.head_bucket(Bucket=BUCKET_NAME)
        print(f"Bucket '{BUCKET_NAME}' already exists.")
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code in ("404", "NoSuchBucket"):
            print(f"Creating bucket '{BUCKET_NAME}' in {REGION}...")
            # Regions outside us-east-1 require LocationConstraint
            s3_client.create_bucket(
                Bucket=BUCKET_NAME,
                BucketNamespace="account-regional",
                CreateBucketConfiguration={"LocationConstraint": REGION},
            )
            print("Bucket created.")
        else:
            raise


def configure_public_website():
    # Disable Block Public Access so the bucket policy can allow public reads
    print("Disabling Block Public Access...")
    s3_client.put_public_access_block(
        Bucket=BUCKET_NAME,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": False,
            "IgnorePublicAcls": False,
            "BlockPublicPolicy": False,
            "RestrictPublicBuckets": False,
        },
    )

    # Apply Public Read Bucket Policy
    print("Applying public read bucket policy...")
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "PublicReadGetObject",
                "Effect": "Allow",
                "Principal": "*",
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{BUCKET_NAME}/*",
            }
        ],
    }
    s3_client.put_bucket_policy(
        Bucket=BUCKET_NAME,
        Policy=json.dumps(bucket_policy),
    )


def upload_files():
    for file_info in FILES_TO_UPLOAD:
        local_path = file_info["local_path"]
        if not os.path.exists(local_path):
            print(f"Warning: '{local_path}' not found locally, skipping.")
            continue

        s3_client.upload_file(
            Filename=local_path,
            Bucket=BUCKET_NAME,
            Key=file_info["s3_key"],
            ExtraArgs={"ContentType": file_info["content_type"]},
        )
        print(f"Uploaded '{local_path}' -> s3://{BUCKET_NAME}/{file_info['s3_key']}")


def main() -> int:
    ensure_bucket_exists()
    configure_public_website()
    upload_files()

    website_url = f"http://{BUCKET_NAME}.s3.{REGION}.amazonaws.com/index.html"

    print("\nDeployment complete!")
    print(f"Static Website URL: {website_url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
