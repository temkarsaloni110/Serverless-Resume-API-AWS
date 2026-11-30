import json
import os
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])

def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body)
    }

def get_section(section):
    result = table.query(
        KeyConditionExpression=Key("PK").eq("RESUME") & Key("SK").begins_with(section.upper())
    )
    items = result.get("Items", [])
    values = [item["data"] for item in items]
    if section == "personal":
        return values[0] if values else {}
    if section == "skills":
        return values[0] if values else {"skills": []}
    return values

def lambda_handler(event, context):
    path = event.get("path", "/")
    route = path.rstrip("/").split("/")[-1].lower()

    try:
        if route == "personal":
            return response(200, get_section("personal"))
        if route == "experience":
            return response(200, {"experience": get_section("experience")})
        if route == "education":
            return response(200, {"education": get_section("education")})
        if route == "skills":
            return response(200, get_section("skills"))
        if route == "resume":
            return response(200, {
                "personal": get_section("personal"),
                "experience": get_section("experience"),
                "education": get_section("education"),
                "skills": get_section("skills")
            })
        return response(404, {"message": "Endpoint not found"})
    except Exception as exc:
        print(f"Error while reading resume data: {exc}")
        return response(500, {"message": "Unable to retrieve resume data"})
