import sys
import boto3
from botocore.exceptions import ClientError

REGION = "<your_region>"  # Replace with your AWS region
TABLE_NAME = "voting_table"

dynamodb = boto3.resource("dynamodb", region_name=REGION)

candidates = [
    "Java",
    "C/C++",
    "Python",
    "OCaml",
    "PDDL",
    "Prolog",
    "Answer Set Programming",
    "PHP"
]

def ensure_table_exists():
    try:
        table = dynamodb.Table(TABLE_NAME) # pyright: ignore[reportAttributeAccessIssue]
        table.load()
        print(f"Found existing table '{TABLE_NAME}' in {REGION}.")
        return table
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceNotFoundException":
            print(f"Table '{TABLE_NAME}' not found in {REGION}. Creating it now...")
            table = dynamodb.create_table( # pyright: ignore[reportAttributeAccessIssue]
                TableName=TABLE_NAME,
                KeySchema=[
                    {"AttributeName": "id", "KeyType": "HASH"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "id", "AttributeType": "S"}
                ],
                BillingMode="PAY_PER_REQUEST"
            )
            print("Waiting for table to become ACTIVE...")
            table.wait_until_exists()
            print(f"Table '{TABLE_NAME}' is ready!")
            return table
        raise


def seed_candidates(table):
    with table.batch_writer() as batch:
        for candidate in candidates:
            batch.put_item(
                Item={
                    "id": candidate,
                    "Count": 0
                }
            )
            print(f"Added: {candidate} (Count: 0)")


def main() -> int:
    voting_table = ensure_table_exists()
    seed_candidates(voting_table)
    print("All 8 items created successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
