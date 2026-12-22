import urllib.request
import urllib.parse
import http.cookiejar
from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl


def get_shareable_session_url(
    original_url: str,
    username: str = "admin",
    password: str = "admin123",
    ttl: int = 3600,
) -> tuple[str, str]:
    parsed = urlparse(original_url.strip())
    base_url = f"{parsed.scheme}://{parsed.netloc}"
    login_url = f"{base_url}/login"

    # Set up a cookie jar to capture cookies returned by the server
    cookie_jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

    # Log in to obtain the session cookie for this URL's server
    form_data = urlencode({
        "username": username,
        "password": password,
        "ttl": ttl,
    }).encode("utf-8")

    req = urllib.request.Request(login_url, data=form_data, method="POST")
    opener.open(req)

    # Extract 'mem_session_id' from the captured cookies
    session_id = None
    for cookie in cookie_jar:
        if cookie.name == "mem_session_id":
            session_id = cookie.value
            break

    if not session_id:
        raise ValueError("Could not extract 'mem_session_id' cookie from the server.")

    # Attach the extracted session_id to the original URL
    query_params = dict(parse_qsl(parsed.query))
    query_params["session_id"] = session_id
    shareable_url = urlunparse(parsed._replace(query=urlencode(query_params)))

    return session_id, shareable_url


if __name__ == "__main__":
    url = input("Enter the logged-in URL (e.g., http://127.0.0): ")

    extracted_cookie, final_url = get_shareable_session_url(url)
    print(f"\nExtracted Cookie (mem_session_id): {extracted_cookie}")
    print(f"Shareable URL for Another Browser:\n{final_url}")
