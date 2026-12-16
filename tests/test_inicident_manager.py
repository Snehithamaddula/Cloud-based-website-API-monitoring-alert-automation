from src.incident_man import incident_manager
def test_incident():
    manager=incident_manager()
    result={
        'api_name':'POST API',
        'status':'UNHEALTHY',
        'reason':'HTTP 500'
    }
    event=manager.process_result(result)
    assert event['event']=='incident opened'
def test_ongoing_incident():
    manager=incident_manager()
    failure={
        'api_name':'POST API',
        'status':'UNHEALTHY',
        'reason':'HTTP 500'
    }
    manager.process_result(failure)
    event= manager.process_result(failure)
    assert event['event']=='incident ongoing'
def test_incident_recovery():
    manager=incident_manager()
    failure={
        'api_name':'POST API',
        'status':'UNHEALTHY',
        'reason':'HTTP 500'
    }
    recovery={
        'api_name':'POST API',
        'status':'HEALTHY',
        'reason':'all checks passed'
    }
    manager.process_result(failure)
    event=manager.process_result(recovery)
    assert event['event']=='incident resolved'
def test_healthy_api():
    manager=incident_manager()
    result={
        'api_name':'POST API',
        'status':'HEALTHY',
        'reason':'all checks passed'
    }
    event=manager.process_result(result)
    assert event['event']=='no incident'
def test_incident_persists_after_restart(tmp_path):
    db_path=tmp_path/"incidents.db"
    failure={
        'api_name':'Posts API',
        'status':'UNHEALTHY',
        'reason':"HTTP 500"
    }
    manager1=incident_manager(db_path)
    event1=manager1.process_result(failure)
    assert event1['event']=="incident opened"

    manager2=incident_manager(db_path)
    event2=manager2.process_result(failure)
    assert event2['event']=="incident ongoing"
def test_incident_reopens_after_recovery(tmp_path):
    db_path=tmp_path/"incidents.db"
    manager=incident_manager(db_path)
    failure={
        'api_name':'Posts API',
        'status':'UNHEALTHY',
        'reason':"HTTP 500"
    }
    recovery={
        'api_name':'Posts API',
        'status':'HEALTHY',
        'reason':"All checks passed"
    }
    first=manager.process_result(failure)
    second=manager.process_result(recovery)
    third=manager.process_result(failure)
    assert first['event']=="incident opened"
    assert second['event']=='incident resolved'
    assert third['event']=='incident opened'

