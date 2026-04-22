import urllib.request
import json

url = "https://www.qbreader.org/api/set-list"
with urllib.request.urlopen(url) as response:
    sets = json.loads(response.read())["setList"]

for s in sets:
    print(s)
