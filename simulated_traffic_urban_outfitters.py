import requests

# simulate a basic "browsing experience" on the Urban Outfitters website
# only vary the user agent, i.e. which browser is used
def urban_outfitters_requests(useragent):
    # setup packet headers for initial connection (modeled after my test connection)
    init_headers = {
        #"Host": "www.urbanoutfitters.com",
        "User-Agent": useragent,
        "Accept": "text/html,text/plain,application/json,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-User": "?1"
    }
    session = requests.Session()

    # now query homepage
    session.get("https://www.urbanoutfitters.com/", headers=init_headers)
    homepage_cookies = session.cookies

    # let's get all those tasty tracking cookies to read them as well, yum
    session.get("https://urbanoutfitters24821z.btttag.com/btt.js", headers=init_headers, cookies=homepage_cookies) # tracker
    #session.get("https://cdn.cookielaw.org/consent/0de85f02-2ae2-44d2-95aa-06b317843bc3/0de85f02-2ae2-44d2-95aa-06b317843bc3.json", headers=init_headers, cookies=homepage_cookies)
    #session.get("https://www.urbanoutfitters.com/__ssobj/core.js+ssdomvar.js+generic-adapter.js", headers=init_headers, cookies=homepage_cookies)
    #session.get("https://cdn.cookielaw.org/consent/0de85f02-2ae2-44d2-95aa-06b317843bc3/0de85f02-2ae2-44d2-95aa-06b317843bc3.json", init_headers, cookies=homepage_cookies)
    #session.get("https://geolocation.onetrust.com/cookieconsentpub/v1/geo/location", init_headers, cookies=homepage_cookies)
    #session.get("https://cdn.cookielaw.org/scripttemplates/202606.1.0/otBannerSdk.js", init_headers, cookies=homepage_cookies)
    #session.get("https://tags.tiqcdn.com/utag/urbanoutfitters/a15-uoweb/prod/utag.js", init_headers, cookies=homepage_cookies)
    session.get("https://cdn.dynamicyield.com/api/8793668/api_dynamic.js", init_headers, cookies=homepage_cookies) # tracker
    session.get("https://cdn.dynamicyield.com/api/8793668/api_static.js", init_headers, cookies=homepage_cookies) # tracker

    post_tracker_cookies = session.cookies

    print(f"Cookies from initial GET request with trackers enabled for {useragent}:")
    print_cookies(post_tracker_cookies)

# helper method to print cookies
def print_cookies(cookiejar):
    for c in cookiejar:
            print(f"Name: {c.name}, Value: {c.value}, Domain: {c.domain}, Path: {c.path}, Expires: {c.expires}, Secure: {c.secure}")

if __name__ == "__main__":
    urban_outfitters_requests("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:161.0) Gecko/20100101 Firefox/161.0")
    #urban_outfitters_requests("Version/10.0 Mobile/14E304 Safari/602.1")