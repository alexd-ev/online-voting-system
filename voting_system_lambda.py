import boto3


dynamodb = boto3.resource("dynamodb")
voting_table = dynamodb.Table("voting_table") # pyright: ignore[reportAttributeAccessIssue]

CORS_HEADERS = {
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Origin": "*",  # Replace with index.html object URL without /index.html
    "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
}


def lambda_handler(event, context):
    req_type = event.get("type", "get")
    candidate_id = event.get("id")

    if not candidate_id:
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": {"error": "Missing candidate id"}
        }

    # Handle GET or OPTIONS requests
    if req_type in ("get", "options"):
        response = voting_table.get_item(Key={"id": candidate_id})
        item = response.get("Item", {})
        count = int(item.get("count", 0))

        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": {
                "count": count
            }
        }

    # Handle UPDATE (Vote) requests
    if req_type == "update":
        # Atomically increment count by 1 to avoid race conditions (initialises to 0 if item doesn't exist)
        update_resp = voting_table.update_item(
            Key={"id": candidate_id},
            UpdateExpression="SET #c = if_not_exists(#c, :start) + :inc",
            ExpressionAttributeNames={"#c": "count"},
            ExpressionAttributeValues={":start": 0, ":inc": 1},
            ReturnValues="UPDATED_NEW"
        )

        new_count = int(update_resp["Attributes"]["count"])

        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": {
                "count": new_count
            }
        }

    return {
        "statusCode": 400,
        "headers": CORS_HEADERS,
        "body": {
            "error": "Invalid request type"
        }
    }
