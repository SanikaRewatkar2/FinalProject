# Source - https://stackoverflow.com/a/77558329 and https://www.geeksforgeeks.org/python/retrieving-cookies-in-python/ 
import requests

# setup headers corresponding to browser
# source: https://stackoverflow.com/questions/31554771/how-can-i-use-cookies-in-python-requests and https://www.geeksforgeeks.org/html/http-headers-user-agent/
headers = {
    "User-Agent": "Version/10.0 Mobile/14E304 Safari/602.1"
}

# https://bobbyhadz.com/blog/how-to-use-cookies-in-python-requests
session = requests.Session()
r = session.get("https://www.urbanoutfitters.com/", headers=headers)
allcookies = session.cookies

for c in allcookies:
    print(f"Name: {c.name}, Value: {c.value}, Domain: {c.domain}, Path: {c.path}")
