# Cloud-based-website-API-monitoring-alert-automation

A serverless Python application that periodically checks external REST APIs, validates their responses, tracks incidents, and sends email notifications when an API becomes unavailable or recovers.

## Key features
- Checks configured REST APIs using HTTP requests.
- Validates expected HTTP status, response time, JSON response format,
  and required fields.
- Retries selected transient request/server failures.
- Tracks incident lifecycle events:
  - INCIDENT_OPENED
  - INCIDENT_ONGOING
  - INCIDENT_RESOLVED
  - NO_INCIDENT
- Persists current incident state in Amazon DynamoDB.
- Runs automatically on a recurring schedule using Amazon EventBridge
  Scheduler.
- Executes the Python application using AWS Lambda.
- Sends email notifications through Amazon SNS when an incident opens
  or resolves.
- Writes execution logs to Amazon CloudWatch.
- Generates CSV monitoring reports.
- 
## Architecture
<img width="535" height="588" alt="image" src="https://github.com/user-attachments/assets/fff445b4-e949-439b-80ea-b55333fdec58" />

## Component responsibilities
EventBridge Scheduler : Invokes the Lambda function on the configured schedule (currently every five minutes).

  AWS Lambda  : Runs the Python monitoring workflow without requiring a continuously running server.

  Python requests  :  Sends HTTP requests to the configured APIs.

  Monitoring/validation logic  :  Checks HTTP status, response time, JSON validity, and required response fields.

  Retry logic  :   Retries configured transient failures before returning a final result.

  DynamoDB (APIIncidents)  :  Persists the current incident state for each monitored API.

  Amazon SNS   :  Sends email notifications for incident opening and recovery events.

  CloudWatch Logs :  Stores Lambda execution logs for troubleshooting and operational visibility.

  CSV reporter : Produces a monitoring report for each execution/run, according to the application's configured report behavior.

  ## Incident lifecycle
  <img width="508" height="503" alt="image" src="https://github.com/user-attachments/assets/64fddec9-6d0e-4077-b3ff-23c180a70a91" />

  ##Notification behavior:
  Incident event Email behavior
  INCIDENT_OPENED     Send an incident alert.
INCIDENT_ONGOING    Do not send a repeated alert.
INCIDENT_RESOLVED   Send a recovery notification.
NO_INCIDENT         No notification.

## Technology stack
- Language: Python
- HTTP client: requests
- AWS SDK: Boto3
- Compute: AWS Lambda
- Scheduling: Amazon EventBridge Scheduler
- Database: Amazon DynamoDB
- Notifications: Amazon SNS
- Logs: Amazon CloudWatch Logs
- Reporting: Python CSV module


