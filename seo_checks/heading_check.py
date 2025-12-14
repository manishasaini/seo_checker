def check_heading(soup, seo_data):
    headings_score = 0
    h1_tags = soup.find_all("h1")
    h2_tags = soup.find_all("h2")
    h3_tags = soup.find_all("h3")

    seo_data["heading_checks"] = []

    # H1 check
    if len(h1_tags) == 1:
        seo_data["heading_checks"].append({
            "status": "success",
            "message": "Proper H1 tag is present"
        })
        seo_data["passed"] += 1
        headings_score += 40
    elif len(h1_tags) > 1:
        seo_data["heading_checks"].append({
            "status": "warning",
            "message": f"Multiple H1 tags found ({len(h1_tags)})"
        })
        seo_data["warning"] += 1
        headings_score += 20
    else:
        seo_data["heading_checks"].append({
            "status": "error",
            "message": "No H1 tag found"
        })
        seo_data["failed"] += 1

    # H2 / H3 hierarchy check
    if h2_tags and h3_tags:
        seo_data["heading_checks"].append({
            "status": "success",
            "message": "Correct H1 → H2 → H3 hierarchy"
        })
        seo_data["passed"] += 1
        headings_score += 50
    elif h2_tags:
        seo_data["heading_checks"].append({
            "status": "warning",
            "message": "H2 tags found but H3 tags are missing"
        })
        seo_data["warning"] += 1
        headings_score += 30
    else:
        seo_data["heading_checks"].append({
            "status": "error",
            "message": "Heading hierarchy is weak (H2/H3 missing)"
        })
        seo_data["failed"] += 1

    seo_data["heading_progress"] = min(headings_score, 100)