import os
import json
import uuid
from datetime import datetime, timezone
import boto3

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("TABLE_NAME")
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    http_method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    query_params = event.get("queryStringParameters") or {}
    body = json.loads(event.get("body") or "{}")

    if http_method == "POST":
        item = {
            "task_id": str(uuid.uuid4()),
            "title": body.get("title", "Untitled Task"),
            "status": "PENDING",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        table.put_item(Item=item)
        return response(201, {"message": "Task created", "task": item})

    if http_method == "GET":
        task_id = query_params.get("task_id")
        if task_id:
            item = table.get_item(Key={"task_id": task_id}).get("Item")
            if not item:
                return response(404, {"error": "Task not found"})
            return response(200, {"task": item})

        items = table.scan().get("Items", [])
        return response(200, {"count": len(items), "tasks": items})

    if http_method == "PUT":
        task_id = query_params.get("task_id") or body.get("task_id")
        if not task_id:
            return response(400, {"error": "task_id is required"})

        new_status = body.get("status", "COMPLETED")
        res = table.update_item(
            Key={"task_id": task_id},
            UpdateExpression="SET #st = :s",
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues={":s": new_status},
            ReturnValues="ALL_NEW"
        )
        return response(200, {"message": "Task updated", "task": res.get("Attributes")})

    if http_method == "DELETE":
        task_id = query_params.get("task_id") or body.get("task_id")
        if not task_id:
            return response(400, {"error": "task_id is required"})

        table.delete_item(Key={"task_id": task_id})
        return response(200, {"message": f"Task '{task_id}' deleted"})

    return response(400, {"error": f"Unsupported method: {http_method}"})

def response(status_code, data):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(data)
    }
