import requests
from flask import request


def check_favicon(soup, seo_data):
    url = request.form.get('url')
    seo_data["favicon_checks"] = []
    favicon_score = 0

    favicon_tag = soup.find(
        "link",
        rel=lambda x: x and ("icon" in x.lower())
    )

    if favicon_tag:
        favicon_href = favicon_tag.get("href", "").strip()

        if favicon_href:
            from urllib.parse import urljoin
            favicon_url = urljoin(url, favicon_href)

            try:
                fav_response = requests.get(favicon_url, timeout=5)

                if fav_response.status_code == 200:
                    seo_data["favicon_checks"].append({
                        "status": "success",
                        "message": "Favicon is properly configured"
                    })
                    seo_data["passed"] += 1
                    favicon_score += 100
                else:
                    seo_data["favicon_checks"].append({
                        "status": "warning",
                        "message": "Favicon link exists but file is not accessible"
                    })
                    seo_data["warning"] += 1
                    favicon_score += 50
            except Exception:
                seo_data["favicon_checks"].append({
                    "status": "warning",
                    "message": "Favicon link exists but could not be validated"
                })
                seo_data["warning"] += 1
                favicon_score += 50
        else:
            seo_data["favicon_checks"].append({
                "status": "error",
                "message": "Favicon link tag is empty"
            })
            seo_data["failed"] += 1
    else:
        seo_data["favicon_checks"].append({
            "status": "error",
            "message": "Favicon is missing"
        })
        seo_data["failed"] += 1

    seo_data["favicon_progress"] = min(favicon_score, 100)