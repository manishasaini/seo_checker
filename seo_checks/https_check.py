import requests
from flask import request


def check_https(soup, seo_data):
    url = request.form.get('url')
    seo_data["https_checks"] = []
    https_score = 0

    from urllib.parse import urlparse

    parsed_url = urlparse(url)

    # Check if URL uses HTTPS
    if parsed_url.scheme == "https":
        seo_data["https_checks"].append({
            "status": "success",
            "message": "SSL certificate is active"
        })
        seo_data["passed"] += 1
        https_score += 50

        # Check HTTP → HTTPS redirect
        http_url = url.replace("https://", "http://", 1)

        try:
            http_response = requests.get(
                http_url,
                timeout=5,
                allow_redirects=False
            )

            if http_response.status_code in [301, 302] and \
                    http_response.headers.get("Location", "").startswith("https://"):
                seo_data["https_checks"].append({
                    "status": "success",
                    "message": "HTTP → HTTPS redirect is properly configured"
                })
                seo_data["passed"] += 1
                https_score += 50
            else:
                seo_data["https_checks"].append({
                    "status": "error",
                    "message": "HTTP → HTTPS redirect is missing"
                })
                seo_data["failed"] += 1
                https_score += 20
        except Exception:
            seo_data["https_checks"].append({
                "status": "warning",
                "message": "Unable to verify HTTP → HTTPS redirect"
            })
            seo_data["warning"] += 1
            https_score += 20

    else:
        seo_data["https_checks"].append({
            "status": "error",
            "message": "Site is not using HTTPS"
        })
        seo_data["failed"] += 1

    seo_data["https_progress"] = min(https_score, 100)