import json
from datetime import *
from deployment_package.src.monitor import monitor_api
from deployment_package.src.reporter import report
from deployment_package.src.dyndb_incidentmanger import dyndb
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent
def load_config():
    config_path=BASE_DIR/"config"/"apis.json"
    with open(config_path,'r')as f:
        config=json.load(f)
    return config['apis']
def run_monitoring():
    apilist=load_config()
    report_results=[]
    execution_results=[]
    for i in apilist:
        output=monitor_api(i)
        inc=dyndb()
        incident=inc.process_result(output)       
        execution_results.append({
            'API':output['api_name'],
            'status':output['status'],
            'incident event':incident['event']
        })
        report_results.append({
            'timestamp':datetime.now(timezone.utc).isoformat(),
            'api_name':output['api_name'],
            "status":output['status'],
            "http_status":output['http_status'],
            "response_time":output['response_time'],
            "reason":output['reason'],
            "incident_event":incident['event']

        })
    reportfile=report(report_results)
    return{"message":"Monitoring is completed",
            "results":execution_results,
            "report":str(reportfile)}
def main():
    result=run_monitoring()
    print(result)
if __name__=="__main__":
    main()
