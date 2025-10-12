import json

def lambda_handler(event, context):
    # Log the received event for debugging purposes
    print("Received event:", json.dumps(event))

    # Extract HTTP method and path from the event
    http_method = event.get("httpMethod", "")
    path = event.get("path", "")

    # Simple routing based on HTTP method and path
    if http_method == "GET" and path == "/":
        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Hello from the Canary Lambda V1.0.4!"})
        }
    elif http_method == "GET" and path == "/status":
        return {
            "statusCode": 200,
            "body": json.dumps({"status": "Lambda is healthy"})
        }
    else:
        return {
            "statusCode": 404,
            "body": json.dumps({"error": "Not Found"})
        }