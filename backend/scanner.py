import httpx
from urllib.parse import urljoin
from backend.security import normalize_and_validate_url, validate_redirect_url
from backend.analyzer import analyze_response

MAX_REDIRECTS = 3
TIMEOUT_SECONDS = 10

async def scan_website(raw_url: str):
    current_url = normalize_and_validate_url(raw_url)
    redirect_chain = []

    # Redirects are handled manually so each destination is validated before following it.
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(TIMEOUT_SECONDS),
        follow_redirects=False,
        verify=True,
        headers={"User-Agent": "SecuLens-Security-Analyzer/1.0"}
    ) as client:
        for hop in range(MAX_REDIRECTS + 1):
            async with client.stream("GET", current_url) as response:
                status_code = response.status_code
                headers = response.headers
                set_cookies = response.headers.get_list("set-cookie")

                if status_code in (301, 302, 303, 307, 308) and headers.get("location"):
                    if hop == MAX_REDIRECTS:
                        raise ValueError("The website exceeded the maximum redirect limit.")
                    next_url = urljoin(current_url, headers["location"])
                    current_url = validate_redirect_url(next_url)
                    redirect_chain.append(current_url)
                    continue

                analysis = analyze_response(current_url, headers, set_cookies)
                return {
                    "url": current_url,
                    "status_code": status_code,
                    "redirects": redirect_chain,
                    **analysis
                }

    raise ValueError("The website could not be scanned.")
