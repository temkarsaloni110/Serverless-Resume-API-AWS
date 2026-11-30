import argparse
import json
import boto3

def main():
    parser = argparse.ArgumentParser(description="Load resume.json into the Resume DynamoDB table.")
    parser.add_argument("--table", required=True, help="DynamoDB table name")
    parser.add_argument("--region", default=None, help="AWS region, e.g. ap-south-1")
    parser.add_argument("--file", default="resume.json", help="Path to resume JSON file")
    args = parser.parse_args()

    session = boto3.Session(region_name=args.region)
    dynamodb = session.resource("dynamodb")
    table = dynamodb.Table(args.table)

    with open(args.file, "r", encoding="utf-8") as file:
        resume = json.load(file)

    with table.batch_writer() as batch:
        personal = resume.get("personal", {})
        batch.put_item(Item={"PK": "RESUME", "SK": "PERSONAL#001", "data": personal})

        for index, item in enumerate(resume.get("experience", []), start=1):
            batch.put_item(Item={
                "PK": "RESUME", "SK": f"EXPERIENCE#{index:03d}", "data": item
            })

        for index, item in enumerate(resume.get("education", []), start=1):
            batch.put_item(Item={
                "PK": "RESUME", "SK": f"EDUCATION#{index:03d}", "data": item
            })

        batch.put_item(Item={
            "PK": "RESUME", "SK": "SKILLS#001",
            "data": resume.get("skills", {"skills": []})
        })

    print(f"Loaded resume records into DynamoDB table: {args.table}")

if __name__ == "__main__":
    main()
