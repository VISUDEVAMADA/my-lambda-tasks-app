# Serverless Task Tracker CRUD API (AWS Lambda + DynamoDB + API Gateway)

## Required AWS Resources (ap-south-2)
1. **DynamoDB Table:** TasksTable (Partition key: 	ask_id [String])
2. **IAM Role (MyLambdaDynamoRole):** AmazonDynamoDBFullAccess + AWSLambdaBasicExecutionRole
3. **Lambda Function (TaskTrackerFunction):** Python 3.12 with environment variable TABLE_NAME=TasksTable
4. **Trigger:** API Gateway HTTP API (Open)
