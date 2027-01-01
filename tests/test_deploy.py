import unittest
from unittest.mock import patch, mock_open
import io
from scripts.deploy import verify_preview, release_message, multipart, chunks, request
class DeployTests(unittest.TestCase):
    def setUp(self):
        self.commit='a'*40
        self.digest='b'*64
        self.record={'project_name':'soul','environment':'preview','latest_stage':{'status':'success'},'deployment_trigger':{'metadata':{'commit_hash':self.commit,'commit_message':release_message(self.digest)}}}
    def test_exact_preview(self): verify_preview(self.record,self.commit,self.digest)
    def test_different_commit(self):
        with self.assertRaises(ValueError): verify_preview(self.record,'c'*40,self.digest)
    def test_changed_distribution(self):
        with self.assertRaises(ValueError): verify_preview(self.record,self.commit,'c'*64)
    def test_production_is_not_preview(self):
        self.record['environment']='production'
        with self.assertRaises(ValueError): verify_preview(self.record,self.commit,self.digest)
    def test_failed_or_wrong_project(self):
        self.record['latest_stage']['status']='failure'
        with self.assertRaises(ValueError): verify_preview(self.record,self.commit,self.digest)
        self.record['latest_stage']['status']='success'; self.record['project_name']='other'
        with self.assertRaises(ValueError): verify_preview(self.record,self.commit,self.digest)
    def test_multipart(self):
        body,ctype=multipart({'manifest':'{"/index.html":"hash"}'},{'_headers':b'x'})
        self.assertIn(b'name="manifest"\r\n\r\n{',body)
        self.assertIn(b'name="_headers"; filename="_headers"',body)
        self.assertIn('boundary=',ctype)
    def test_chunks(self): self.assertEqual(list(chunks([1,2,3],2)), [[1,2],[3]])
    def test_bad_digest(self):
        with self.assertRaises(ValueError): release_message('not-a-digest')

class ResponseTests(unittest.TestCase):
    def test_upsert_ack_has_no_result(self):
        with patch("scripts.deploy.urllib.request.urlopen", return_value=io.BytesIO(b'{"success":true,"errors":[]}')):
            self.assertIsNone(request('/pages/assets/upsert-hashes','fake',method='POST',obj={'hashes':[]}))
    def test_other_missing_result_fails_closed(self):
        with patch("scripts.deploy.urllib.request.urlopen", return_value=io.BytesIO(b'{"success":true,"errors":[]}')):
            with self.assertRaises(RuntimeError):
                request('/pages/assets/check-missing','fake',method='POST',obj={'hashes':[]})
