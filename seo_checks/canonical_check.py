from flask import request


def check_canonical(soup, seo_data):
    url = request.form.get('url')
    seo_data["canonical_checks"] = []
    canonical_score = 0

    canonical_tags = soup.find_all("link", rel="canonical")

    if len(canonical_tags) == 1:
        canonical_href = canonical_tags[0].get("href", "").strip()

        if canonical_href:
            seo_data["canonical_checks"].append({
                "status": "success",
                "message": "Canonical tag is present"
            })
            seo_data["passed"] += 1
            canonical_score += 70

            # Optional: check same domain
            from urllib.parse import urlparse
            page_domain = urlparse(url).netloc
            canonical_domain = urlparse(canonical_href).netloc

            if canonical_domain == "" or canonical_domain == page_domain:
                seo_data["canonical_checks"].append({
                    "status": "success",
                    "message": "Canonical URL points to the correct domain"
                })
                seo_data["passed"] += 1
                canonical_score += 30
            else:
                seo_data["canonical_checks"].append({
                    "status": "warning",
                    "message": "Canonical URL points to a different domain"
                })
                seo_data["warning"] += 1
                canonical_score += 10
        else:
            seo_data["canonical_checks"].append({
                "status": "error",
                "message": "Canonical tag is empty"
            })
            seo_data["failed"] += 1

    elif len(canonical_tags) > 1:
        seo_data["canonical_checks"].append({
            "status": "warning",
            "message": f"Multiple canonical tags found ({len(canonical_tags)})"
        })
        seo_data["warning"] += 1
        canonical_score += 20

    else:
        seo_data["canonical_checks"].append({
            "status": "error",
            "message": "Canonical tag is missing"
        })
        seo_data["failed"] += 1

    seo_data["canonical_progress"] = min(canonical_score, 100)