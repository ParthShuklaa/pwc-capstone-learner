import io,json,unittest
from unittest.mock import patch
from app import run,evaluate,application
class DemoTests(unittest.TestCase):
    def test_gate(self):self.assertTrue(evaluate()["gate_passed"])
    def test_live_success(self):
        with patch("app.foundry_analysis",return_value=("Advisory only",150)):
            r=run("exception","approve",mode="foundry")
            self.assertEqual(r["status"],"review_staged")
            self.assertEqual(r["reported_model_tokens"],150)
    def test_live_failure(self):
        with patch("app.foundry_analysis",side_effect=TimeoutError):
            self.assertEqual(run("exception","approve",mode="foundry")["status"],"provider_failed")
    def test_auth(self):
        with patch.dict("os.environ",{"WEBSITE_SITE_NAME":"test","DEMO_PASSWORD":""}):
            statuses=[];application({"PATH_INFO":"/","REQUEST_METHOD":"GET"},lambda s,h:statuses.append(s))
            self.assertEqual(statuses,["401 Unauthorized"])
    def test_wsgi(self):
        b=b'{"case":"unauthorized"}';status=[]
        env={"PATH_INFO":"/api/run","REQUEST_METHOD":"POST","CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(b)),"wsgi.input":io.BytesIO(b)}
        with patch.dict("os.environ",{},clear=True):
            r=json.loads(b"".join(application(env,lambda s,h:status.append(s))))
        self.assertEqual(status,["200 OK"]);self.assertEqual(r["status"],"permission_denied")
if __name__=="__main__":unittest.main()
