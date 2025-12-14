import requests
from flask import request


def check_robots(soup, seo_data):
    url = request.form.get('url')
    seo_data["robots_checks"] = []
    robots_score = 0

    from urllib.parse import urljoin

    robots_url = urljoin(url.rstrip("/") + "/", "robots.txt")

    try:
        robots_response = requests.get(robots_url, timeout=5)

        if robots_response.status_code == 200:
            seo_data["robots_checks"].append({
                "status": "success",
                "message": "robots.txt file is accessible"
            })
            seo_data["passed"] += 1
            robots_score += 60

            robots_content = robots_response.text.lower()

            # Check sitemap entry inside robots.txt
            if "sitemap:" in robots_content:
                seo_data["robots_checks"].append({
                    "status": "success",
                    "message": "Sitemap URL is present in robots.txt"
                })
                seo_data["passed"] += 1
                robots_score += 40
            else:
                seo_data["robots_checks"].append({
                    "status": "error",
                    "message": "Sitemap URL is missing in robots.txt"
                })
                seo_data["failed"] += 1
                robots_score += 20
        else:
            seo_data["robots_checks"].append({
                "status": "error",
                "message": "robots.txt file is not accessible"
            })
            seo_data["failed"] += 1

    except Exception:
        seo_data["robots_checks"].append({
            "status": "error",
            "message": "Unable to access robots.txt"
        })
        seo_data["failed"] += 1

    seo_data["robots_progress"] = min(robots_score, 100)
