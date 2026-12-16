def validate_response(data,required_fields):
    if not isinstance(data,dict):
        return False,"response is not a json object"
    missing_fields=[i for i in required_fields if i not in data ]
    if missing_fields:
        return False,f"Missing fields :{missing_fields}"
    return True,"Validation passed"



import requests
import time
def check_api(api_config,max_retries=2):
    url=api_config["url"]
    for attempt in range(max_retries+1):
        try:
            response=requests.get(url,timeout=10)
            response_time=response.elapsed.total_seconds()
            if response.status_code in [500,502,503,504]:
                if attempt<max_retries:
                    wait_time=2**(attempt+1)
                    print(f"server error:{response.status_code}")
                    print(f"retrying in {wait_time} seconds")
                    time.sleep(wait_time)
                    continue 

            return{
                'response':response,
                "response_time":response_time,
                'error':None,
                'attempts':attempt+1
            }
        except requests.exceptions.Timeout:
            # for attempt in range(max_retries+1):
            #     if attempt<max_retries:
            if attempt<max_retries:
                wait_time=2**(attempt+1)
                print(f"Request failed.retrying in {wait_time} seconds")
                continue
            return{
                'response':None,
                "response_time":None,
                'error':"API request timedout",
                'attempts':attempt+1
            }
        except requests.exceptions.RequestException as error:
            if attempt<max_retries:
                wait_time=2**(attempt+1)
                print(f"Request failed.retrying in {wait_time} seconds")
                continue
            return{
                'response':None,
                "response_time":None,
                'error':str(error),
                'attempts':attempt+1
                }




def monitor_api(api_config):
    result=check_api(api_config)
    if result["error"]:
        return{
            'api_name':api_config['name'],
            'status':"UNHEALTHY",
            'reason':result['error'],
            'attempts':result['attempts']
            }
    response=result['response']
    response_time=result['response_time']
    if response.status_code!=api_config['expected_status']:
        return{
            'api_name':api_config['name'],
            'status':"UNHEALTHY",
            'http_status':response.status_code,
            "response_time":response_time,
            'reason':"unexpected http status",
            'attempts':result['attempts']
        }
    if response_time>api_config['max_response_time']:
        return{
            'api_name':api_config['name'],
            'status':"UNHEALTHY",
            'http_status':response.status_code,
            "response_time":response_time,
            'reason':"response time exceeded",
            'attempts':result['attempts']
        }
    try:
        data=response.json()
    except ValueError:
        return{
            'api_name':api_config['name'],
            'status':"UNHEALTHY",
            'http_status':response.status_code,
            "response_time":response_time,
            'reason':'invalid json response'
        }
    isvalid,message=validate_response(data,api_config['required_fields'])
    if isvalid:
        return{
            'api_name':api_config['name'],
            'status':"HEALTHY",
            'http_status':response.status_code,
            "response_time":response_time,
            'reason':message
        }
    return{
        'api_name':api_config['name'],
            'status':"UNHEALTHY",
            'http_status':response.status_code,
            "response_time":response_time,
            'reason':message
    }


