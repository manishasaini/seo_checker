def check_meta(soup, seo_data):
    seo_data["meta_checks"] = []
    meta_score = 0

    meta_tag = soup.find("meta", attrs={"name": "description"})

    if meta_tag and meta_tag.get("content"):
        meta_desc = meta_tag.get("content").strip()
        seo_data["meta_description"] = meta_desc
        meta_length = len(meta_desc)

        if 140 <= meta_length <= 160:
            seo_data["meta_checks"].append({
                "status": "success",
                "message": f"Meta description length is ideal ({meta_length} characters)"
            })
            seo_data["passed"] += 1
            meta_score += 60
        else:
            seo_data["meta_checks"].append({
                "status": "error",
                "message": f"Meta description should be 140–160 characters (current: {meta_length})"
            })
            seo_data["failed"] += 1

        cta_words = ["learn", "discover", "get", "try", "find", "read", "explore"]
        if any(word in meta_desc.lower() for word in cta_words):
            seo_data["meta_checks"].append({
                "status": "success",
                "message": "Meta description contains a call-to-action"
            })
            seo_data["passed"] += 1
            meta_score += 40
        else:
            seo_data["meta_checks"].append({
                "status": "warning",
                "message": "Consider adding a call-to-action in meta description"
            })
            seo_data["warning"] += 1
            meta_score += 20
    else:
        seo_data["meta_description"] = "Not Found"
        seo_data["meta_checks"].append({
            "status": "error",
            "message": "Meta description tag is missing"
        })
        seo_data["failed"] += 1
        meta_score = 0

    seo_data["meta_progress"] = min(meta_score, 100)