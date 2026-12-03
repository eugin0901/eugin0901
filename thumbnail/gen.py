import json,urllib.request,base64,sys
p=open(sys.argv[1]).read(); out=sys.argv[2]
req=urllib.request.Request('https://api.openai.com/v1/images/generations',
 data=json.dumps({"model":"gpt-image-2","prompt":p,"size":"1024x1536","quality":"high","n":1}).encode(),
 headers={"Content-Type":"application/json","Authorization":"Bearer proxy-injected"})
try:
  r=json.load(urllib.request.urlopen(req,timeout=400))
  open(out,'wb').write(base64.b64decode(r['data'][0]['b64_json'])); print("ok",out)
except urllib.error.HTTPError as e: print(e.code,e.read()[:500])
