def check_image(soup, seo_data):
    seo_data["image_checks"] = []
    image_score = 0

    images = soup.find_all("img")
    missing_alt = [img for img in images if not img.get("alt")]

    if images:
        if not missing_alt:
            seo_data["image_checks"].append({
                "status": "success",
                "message": "All images have ALT attributes"
            })
            seo_data["passed"] += 1
            image_score = 100
        else:
            seo_data["image_checks"].append({
                "status": "warning",
                "message": f"{len(missing_alt)} images missing ALT attributes"
            })
            seo_data["warning"] += 1
            image_score = 50
    else:
        seo_data["image_checks"].append({
            "status": "warning",
            "message": "No images found on the page"
        })
        seo_data["warning"] += 1
        image_score = 30

    seo_data["image_progress"] = image_score