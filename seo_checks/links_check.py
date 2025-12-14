from flask import request


def check_links(soup, seo_data):
    url = request.form.get('url')
    links_score = 0
    seo_data["link_checks"] = []

    all_links = soup.find_all("a", href=True)

    internal_links = []
    external_links = []
    broken_internal = []
    external_without_nofollow = []

    from urllib.parse import urlparse

    base_domain = urlparse(url).netloc

    for link in all_links:
        href = link.get("href").strip()

        # Ignore empty and anchors
        if href.startswith("#") or href == "":
            continue

        parsed = urlparse(href)

        # Internal links
        if parsed.netloc == "" or base_domain in parsed.netloc:
            internal_links.append(href)

            # Broken internal (basic check)
            if href.startswith("#"):
                broken_internal.append(href)

        # External links
        else:
            external_links.append(href)

            rel = link.get("rel", [])
            if "nofollow" not in rel:
                external_without_nofollow.append(href)

    # Internal links check
    if not broken_internal:
        seo_data["link_checks"].append({
            "status": "success",
            "message": "No broken internal links found"
        })
        seo_data["passed"] += 1
        links_score += 50
    else:
        seo_data["link_checks"].append({
            "status": "error",
            "message": f"{len(broken_internal)} broken internal links found"
        })
        seo_data["failed"] += 1
        links_score += 20

    # External nofollow check
    if external_without_nofollow:
        seo_data["link_checks"].append({
            "status": "warning",
            "message": f"{len(external_without_nofollow)} external links missing rel='nofollow'"
        })
        seo_data["warning"] += 1
        links_score += 20
    else:
        seo_data["link_checks"].append({
            "status": "success",
            "message": "All external links use rel='nofollow'"
        })
        seo_data["passed"] += 1
        links_score += 50

    seo_data["link_progress"] = min(links_score, 100)