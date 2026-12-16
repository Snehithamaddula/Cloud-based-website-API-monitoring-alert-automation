import boto3
from datetime import *
import os


class dyndb:
    def __init__(self):
        dynamodb=boto3.resource("dynamodb",region_name="ap-southeast-2")
        self.table=dynamodb.Table("API_Incidents")
        self.topic_arn=os.environ.get("SNS_TOPIC_ARN")
        if not self.topic_arn:
            raise ValueError("SNS_TOPIC_ARN environent variable is missing")
        self.sns=boto3.client("sns")
        

    def sns_publish(self,subject,message):
        response=self.sns.publish(
            TopicArn=self.topic_arn,
            Subject=subject[:100],
            Message=message
        )
        
        return response
    
    def process_result(self,result):
            api_name=result['api_name']
            current_status=result['status']
            reason=result.get("reason","")
            now=datetime.now(timezone.utc).isoformat()
            #check if that api record is present in db
            response=self.table.get_item(Key={'api_name':api_name})
            item=response.get("Item")
            if item: 
                if item['status']=="UNHEALTHY":#prev status
                    if current_status=="UNHEALTHY":#current status
                        self.table.update_item(Key={"api_name":api_name},#last checked at
                                               UpdateExpression="SET #last_checked_at= :n",
                                               ExpressionAttributeNames={"#last_checked_at":"last_checked_at"},
                                               ExpressionAttributeValues={":n":now}) 
                        return{
                                                'event':'incident ongoing',
                                                'api_name':api_name,
                                                'message':"incident is still going on"
                                            }
        
                    else:#current status healthy
                        self.table.update_item(Key={"api_name":api_name},#status-resolved,last checked at,resolved at
                                               UpdateExpression="SET #s=:s,#lca=:n,#ra=:no",
                                               ExpressionAttributeNames={'#s':'status','#lca':'last_checked_at','#ra':'resolved_at'},
                                               ExpressionAttributeValues={':s':"HEALTHY",':n':now,':no':now}) 
                        subject=f"API recovered: {api_name}"#sending sns notifiction
                        message=f"""API incident has been resolved
                        api_name:{api_name},
                        status:"HEALTHY",
                        reason:{reason}"""
                        self.sns_publish(subject,message)
                        
                        return{
                                                'event':"incident resolved",
                                                'api_name':api_name,
                                                "message":"api has recoverd"
                                            }
                else:#prev healthy
                    if current_status=="UNHEALTHY":
                        self.table.put_item(Item={
                            "api_name":api_name,
                            'status':"UNHEALTHY",
                            'opened_at':now,
                            'last_checked_at':now,
                            'resolved_at':None,
                            'reason':reason
                        })
                        subject=f"API ALERT: {api_name} is DOWN"
                        message=f"""An API incident has been detected
                        api_name:{api_name},
                        status:"UNHEALTHY",
                        Reason:{reason}"""
                        self.self.sns_publish(subject,message)
                        return{
                            'event':'incident opened',
                            'api_name':api_name,
                            'message':result['reason']
                            }
                    
                    else:#current status healthy:
                        return{
                                'event':"no incident",
                                'api_name':api_name,
                                "message":"api is healthy"
                                }
            else:
                if current_status=="UNHEALTHY":
                    self.table.put_item(Item={
                                                "api_name":api_name,
                                                'status':"UNHEALTHY",
                                                'opened_at':now,
                                                'last_checked_at':now,
                                                'resolved_at':None,
                                                'reason':reason
                                            })
                    subject=f"API ALERT: {api_name} is DOWN"
                    message=f"""An API incident has been detected
                                api_name:{api_name},
                                status:"UNHEALTHY",
                                Reason:{reason}"""
                    self.self.sns_publish(subject,message)
                    return{
                            'event':'incident opened',
                            'api_name':api_name,
                            'message':result['reason']
                            }
                else:
                    return{
                            'event':"no incident",
                            'api_name':api_name,
                            "message":"api is healthy"
                            }
                

   
