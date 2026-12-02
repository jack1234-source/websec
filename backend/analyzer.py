from urllib.parse import urlparse

HEADER_RULES = [
    ("Strict-Transport-Security", 15, "Tells browsers to use HTTPS for future visits."),
    ("Content-Security-Policy", 20, "Helps reduce cross-site scripting and content-injection risks."),
    ("X-Content-Type-Options", 10, "Prevents MIME-type sniffing."),
    ("X-Frame-Options", 10, "Helps prevent clickjacking in older browsers."),
    ("Referrer-Policy", 10, "Controls how much referrer information is shared."),
    ("Permissions-Policy", 10, "Restricts access to browser features such as camera and microphone."),
]

def analyze_response(url: str, headers, cookies):
    is_https = urlparse(url).scheme == "https"
    checks = []

    checks.append({
        "name": "HTTPS",
        "status": "pass" if is_https else "fail",
        "weight": 15,
        "details": "The target was reached over HTTPS." if is_https else "The target URL uses HTTP rather than HTTPS.",
        "recommendation": "Serve the website over HTTPS and redirect HTTP traffic to HTTPS." if not is_https else "Keep HTTPS enabled and renew certificates before expiry."
    })

    for header, weight, explanation in HEADER_RULES:
        value = headers.get(header)
        checks.append({
            "name": header,
            "status": "pass" if value else "fail",
            "weight": weight,
            "details": f"Header detected: {value[:180]}" if value else f"{header} was not present in the response.",
            "recommendation": f"Configure {header}. {explanation}" if not value else "Review the policy value periodically to ensure it matches your application."
        })

    cookie_items = cookies or []
    if cookie_items:
        insecure = []
        for cookie in cookie_items:
            lower = cookie.lower()
            missing = []
            if "secure" not in lower:
                missing.append("Secure")
            if "httponly" not in lower:
                missing.append("HttpOnly")
            if "samesite" not in lower:
                missing.append("SameSite")
            if missing:
                insecure.append(", ".join(missing))
        cookie_pass = len(insecure) == 0
        checks.append({
            "name": "Cookie security",
            "status": "pass" if cookie_pass else "fail",
            "weight": 15,
            "details": "All observed cookies include Secure, HttpOnly and SameSite." if cookie_pass else f"{len(insecure)} observed cookie(s) may be missing security attributes.",
            "recommendation": "Set Secure, HttpOnly and an appropriate SameSite attribute on session cookies." if not cookie_pass else "Continue reviewing cookie scope and expiration."
        })
    else:
        checks.append({
            "name": "Cookie security",
            "status": "info",
            "weight": 0,
            "details": "No Set-Cookie header was observed in this response.",
            "recommendation": "If the application uses session cookies, verify their flags on authenticated pages."
        })

    applicable = [c for c in checks if c["weight"] > 0]
    max_score = sum(c["weight"] for c in applicable)
    earned = sum(c["weight"] for c in applicable if c["status"] == "pass")
    score = round((earned / max_score) * 100) if max_score else 0

    if score >= 90:
        grade, label = "A", "Strong baseline"
    elif score >= 80:
        grade, label = "B", "Good baseline"
    elif score >= 65:
        grade, label = "C", "Needs improvement"
    elif score >= 45:
        grade, label = "D", "Weak security posture"
    else:
        grade, label = "F", "Critical improvements needed"

    return {
        "score": score,
        "grade": grade,
        "label": label,
        "checks": checks,
        "summary": {
            "passed": sum(c["status"] == "pass" for c in checks),
            "failed": sum(c["status"] == "fail" for c in checks),
            "info": sum(c["status"] == "info" for c in checks),
        }
    }
