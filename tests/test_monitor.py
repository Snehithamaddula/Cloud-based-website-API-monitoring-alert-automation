from unittest.mock import patch,Mock
from deployment_package.src.monitor import check_api
def test_monitor_api():
    api_config={'url':"https://example.com"}
    mock_response=Mock()
    mock_response.status_code=200
    mock_response.elapsed.total_seconds.return_value=0.5
    with patch("src.monitor.requests.get",return_value=mock_response):
        result=check_api(api_config)
    assert result['error'] is None
    assert result['response'].status_code==200
    assert result['attempts']==1
def test_api_timeout():
    api_config={'url':"https://example.com"}
    with patch("src.monitor.requests.get",side_effect=__import__("requests").exceptions.Timeout),patch("src.monitor.time.sleep"):
        result=check_api(api_config,max_retries=2)
        assert result['error'] == "API request timedout"
        assert result['attempts']==3
