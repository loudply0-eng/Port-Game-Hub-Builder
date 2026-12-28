import copy, unittest, qualify as q
m={'versionCode':5,'versionName':'1.0.4','apk':'port-game-hub-5.apk','sha256':'a'*64}
i={'enabled':True,'sourceSha':'b'*40,'prior':copy.deepcopy(m),'versionName':'1.0.5','versionCode':6}
e={'GITHUB_REPOSITORY':q.REPO,'GITHUB_ACTOR_ID':q.OWNER,'GITHUB_TRIGGERING_ACTOR_ID':q.OWNER,'GITHUB_REF':'refs/heads/main','GITHUB_REF_PROTECTED':'true','GITHUB_RUN_ATTEMPT':'1','REVIEWED_SOURCE_SHA':'b'*40}
class Tests(unittest.TestCase):
 def test_exact(self): self.assertEqual(q.intent(i,m,e),('v1.0.5-portgamehub','port-game-hub-6.apk'))
 def test_disabled(self):
  with self.assertRaisesRegex(ValueError,'DISABLED'):q.intent(dict(i,enabled=False),m,e)
 def test_replay(self):
  for k,v in [('versionCode',5),('versionName','1.0.4'),('versionName','01.0.5'),('versionCode',True),('sourceSha','main')]:
   with self.assertRaises(ValueError):q.intent(dict(i,**{k:v}),m,e)
 def test_stale(self):
  with self.assertRaisesRegex(ValueError,'STALE'):q.intent(i,dict(m,sha256='c'*64),e)
 def test_badref(self):
  for k in e:
   with self.assertRaises(ValueError):q.intent(i,m,dict(e,**{k:'wrong'}))
 def test_badhead(self):
  for k,v in [('apk','../bad.apk'),('sha256',''),('versionCode',True),('versionName','2')]:
   with self.assertRaises(ValueError):q.head(dict(m,**{k:v}))
if __name__=='__main__':unittest.main()
