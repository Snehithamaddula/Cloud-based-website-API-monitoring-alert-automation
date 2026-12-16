from pathlib import Path
import csv

def report(results):
    rep_path=Path("/temp/reports")
    rep_path.mkdir(paremts=True,exist_ok=True)
    reportfile=rep_path/"myreports.csv" 
    coloumns=["timestamp","api_name","status","http_status","response_time","reason","incident_event"]
    file_exists=reportfile.exists() and reportfile.stat().st_size>0
    with open(reportfile,"a",newline="") as f:
        data=csv.DictWriter(f,fieldnames=coloumns)
        if not file_exists:
            data.writeheader()
        for i in results:
            data.writerow(i)
        return reportfile
