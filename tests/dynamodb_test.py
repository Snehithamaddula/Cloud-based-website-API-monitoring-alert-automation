import boto3
dynamodb=boto3.resource(
    "dynamodb",
    region_name="ap-southeast-2"
)
table=dynamodb.Table("API_Incidents")#gets reference of the table from aws if present in aws
response=table.table_status
print("connected to dynamodb")
print("Table status:",response)
