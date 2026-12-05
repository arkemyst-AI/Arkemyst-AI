import os, unittest, json, hmac, hashlib
from unittest.mock import patch
os.environ.update(PAGE_ACCESS_TOKEN='test',VERIFY_TOKEN='verify',APP_SECRET='secret',GRAPH_API_VERSION='v99.0')
import app
class Tests(unittest.TestCase):
 def test_content_and_routes(self):
  self.assertEqual(len(app.KB),7)
  with patch.object(app,'send',return_value=True) as send:
   for lang in app.KB:
    self.assertEqual(len(app.KB[lang]['services']),4)
    app.route('test',f'LANG:{lang}')
    app.route('test',f'CONTACT:{lang}')
    for s,item in app.KB[lang]['services'].items():
     self.assertEqual(len(item['faq']),5)
     for action in ('SVC','FAQ','MORE'): app.route('test',f'{action}:{lang}:{s}')
     for i in range(5): app.route('test',f'ANS:{lang}:{s}:{i}')
   for call in send.call_args_list:
    body=call.args[1]
    if 'text' in body: self.assertLessEqual(len(body['text']),2000)
    for q in body.get('quick_replies',[]): self.assertLessEqual(len(q['title']),20)
    self.assertLessEqual(len(body.get('quick_replies',[])),13)
 def test_webhook(self):
  c=app.app.test_client()
  self.assertEqual(c.get('/webhook?hub.mode=subscribe&hub.verify_token=verify&hub.challenge=123').data,b'123')
  self.assertEqual(c.get('/webhook?hub.mode=subscribe&hub.verify_token=wrong').status_code,403)
  raw=json.dumps({'object':'page','entry':[]}).encode()
  self.assertEqual(c.post('/webhook',data=raw).status_code,403)
  sig='sha256='+hmac.new(b'secret',raw,hashlib.sha256).hexdigest()
  self.assertEqual(c.post('/webhook',data=raw,content_type='application/json',headers={'X-Hub-Signature-256':sig}).status_code,200)
  self.assertEqual(c.get('/health').status_code,200)
if __name__=='__main__': unittest.main()
