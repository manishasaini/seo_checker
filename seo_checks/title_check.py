def check_title(soup, seo_data):
    title_tag = soup.find("title")

    if title_tag and title_tag.text.strip():
        title = title_tag.text.strip()
        seo_data["title"] = title
        length = len(title)

        if 50 <= length <= 60:
            seo_data["checks"].append({
                "status": "success",
                "message": f"Perfect title length ({length} characters)"
            })
            seo_data["passed"] += 1
            seo_data["progress"] += 40
        else:
            seo_data["checks"].append({
                "status": "error",
                "message": f"Title length should be 50–60 characters (current: {length})"
            })
            seo_data["failed"] += 1
            seo_data["progress"] += 20

        words = title.lower().split()
        if len(words) == len(set(words)):
            seo_data["checks"].append({
                "status": "success",
                "message": "No duplicate words found in title"
            })
            seo_data["passed"] += 1
            seo_data["progress"] += 40
        else:
            seo_data["checks"].append({
                "status": "warning",
                "message": "Duplicate words found in title"
            })
            seo_data["warning"] += 1
            seo_data["progress"] += 20
    else:
        seo_data["checks"].append({
            "status": "error",
            "message": "Title tag is missing"
        })
        seo_data["failed"] += 1