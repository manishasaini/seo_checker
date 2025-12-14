import requests
from flask import request


def check_sitemap(soup, seo_data):
    url = request.form.get('url')
    seo_data["sitemap_checks"] = []
    sitemap_score = 0

    from urllib.parse import urljoin

    sitemap_url = urljoin(url.rstrip("/") + "/", "sitemap.xml")

    try:
        sitemap_response = requests.get(sitemap_url, timeout=5)

        if sitemap_response.status_code == 200:
            seo_data["sitemap_checks"].append({
                "status": "success",
                "message": "Sitemap found at /sitemap.xml"
            })
            seo_data["passed"] += 1
            sitemap_score += 70

            # GSC submission cannot be verified programmatically
            seo_data["sitemap_checks"].append({
                "status": "warning",
                "message": "Sitemap submission to Google Search Console cannot be verified"
            })
            seo_data["warning"] += 1
            sitemap_score += 20
        else:
            seo_data["sitemap_checks"].append({
                "status": "error",
                "message": "Sitemap not found at /sitemap.xml"
            })
            seo_data["failed"] += 1
            sitemap_score += 20

    except Exception:
        seo_data["sitemap_checks"].append({
            "status": "error",
            "message": "Unable to access sitemap.xml"
        })
        seo_data["failed"] += 1

    seo_data["sitemap_progress"] = min(sitemap_score, 100)