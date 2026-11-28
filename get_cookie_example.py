# Source - https://stackoverflow.com/a/77558329 and https://www.geeksforgeeks.org/python/retrieving-cookies-in-python/ 
import requests

session = requests.Session()
r = session.get("https://www.google.com/")
allcookies = session.cookies.get_dict()

for c in allcookies:
    print(f"{c}: {allcookies.get(c)}")
