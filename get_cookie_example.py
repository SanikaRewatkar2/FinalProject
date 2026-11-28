# Source - https://stackoverflow.com/a/77558329 and https://www.geeksforgeeks.org/python/retrieving-cookies-in-python/ 
import requests

# setup headers corresponding to browser
# source: https://stackoverflow.com/questions/31554771/how-can-i-use-cookies-in-python-requests and https://www.geeksforgeeks.org/html/http-headers-user-agent/
headers = {
    #"User-Agent": "Mozilla/5.0 (Windows NT 6.1; Win64; x64; rv:47.0) Gecko/20100101 Firefox/47.3"
}

# https://bobbyhadz.com/blog/how-to-use-cookies-in-python-requests
session = requests.Session()
r = session.get("https://www.google.com/", headers=headers)
allcookies = session.cookies

for c in allcookies:
    print(f"Name: {c.name}, Value: {c.value}, Domain: {c.domain}, Path: {c.path}")
