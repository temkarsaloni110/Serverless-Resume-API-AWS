# Deploy a Serverless Resume API on AWS

A submission-ready AWS SAM project for the assignment **Deploy a Serverless Resume API on AWS**.

## What it includes

- Amazon API Gateway REST API with routes for personal information, work experience, education, skills, and the complete resume.
- AWS Lambda (Python 3.12) backend.
- Amazon DynamoDB table using a partition key (`PK`) and sort key (`SK`).
- API key authentication and a usage plan with request throttling and quota settings.
- AWS SAM / CloudFormation infrastructure-as-code template.
- A JSON resume data file and a script that loads it into DynamoDB.
- Local sample events and deployment instructions.

> This ZIP contains the project source and infrastructure template. It is **not already deployed** in an AWS account. You must deploy it using your own AWS account to obtain a live API URL and API key. AWS may charge for resources; review the AWS Free Tier and pricing before deployment.

## Project structure

```text
serverless_resume_api_aws/
├── README.md
├── template.yaml
├── resume.json
├── requirements.txt
├── src/
│   └── app.py
├── scripts/
│   └── seed_dynamodb.py
└── events/
    ├── personal.json
    ├── experience.json
    ├── education.json
    ├── skills.json
    └── resume.json
```

## 1. Prerequisites

- An AWS account with permission to create API Gateway, Lambda, DynamoDB, IAM and CloudFormation resources.
- AWS CLI configured with `aws configure`.
- AWS SAM CLI installed.
- Python 3.12.

## 2. Build and deploy

Open a terminal in this project folder:

```bash
sam build
sam deploy --guided
```

During guided deployment:
- Stack name: `serverless-resume-api`
- AWS Region: choose a region near you
- Confirm changes before deploy: `Y`
- Allow SAM to create IAM roles: `Y`
- Save arguments to configuration file: `Y`

After deployment, SAM prints the API base URL in the Outputs section.

## 3. Load the sample resume into DynamoDB

The project includes sample data in `resume.json`. After deployment, find the table name:

```bash
aws cloudformation describe-stacks \
  --stack-name serverless-resume-api \
  --query "Stacks[0].Outputs[?OutputKey=='ResumeTableName'].OutputValue" \
  --output text
```

Then load the data (replace `YOUR_TABLE_NAME` and set your region):

```bash
python scripts/seed_dynamodb.py --table YOUR_TABLE_NAME --region ap-south-1
```

The script reads `resume.json` and writes the records to DynamoDB. It uses the AWS credentials configured in your CLI.

## 4. Get the API key

In AWS Console, open **API Gateway → API keys** and locate the key created for this stack. Reveal/copy its value. Keep it private.

## 5. Test the endpoints

Use the API base URL shown by `sam deploy --guided` and include the API key header:

```bash
curl -H "x-api-key: YOUR_API_KEY" "YOUR_API_URL/personal"
curl -H "x-api-key: YOUR_API_KEY" "YOUR_API_URL/experience"
curl -H "x-api-key: YOUR_API_KEY" "YOUR_API_URL/education"
curl -H "x-api-key: YOUR_API_KEY" "YOUR_API_URL/skills"
curl -H "x-api-key: YOUR_API_KEY" "YOUR_API_URL/resume"
```

All routes use `GET`. Requests without a valid API key should be rejected by API Gateway.

## 6. Example response

`GET /skills`:

```json
{
  "skills": ["Python", "SQL", "HTML", "CSS", "JavaScript"]
}
```

The sample profile is fictional placeholder data. Edit `resume.json` with your own permitted demo data before loading it into DynamoDB.

## 7. Clean up AWS resources

To avoid ongoing charges, delete the stack when you finish:

```bash
aws cloudformation delete-stack --stack-name serverless-resume-api
```

## Assignment requirement mapping

| Assignment requirement | Project implementation |
|---|---|
| RESTful API endpoints | API Gateway routes: `/personal`, `/experience`, `/education`, `/skills`, `/resume` |
| Python Lambda backend | `src/app.py` |
| Resume data in JSON | `resume.json` |
| DynamoDB with partition and sort keys | `template.yaml` defines `PK` and `SK` |
| API key authentication | API Gateway `ApiKeyRequired` |
| Usage plan / throttling | `UsagePlan` with rate, burst and quota limits |
| Infrastructure as Code | `template.yaml` (AWS SAM / CloudFormation) |

## Notes

- The template creates AWS resources only when deployed.
- The sample data is for demonstration; replace it with accurate information you are authorized to publish.
- Do not commit real API keys, AWS credentials, or other secrets to GitHub.
