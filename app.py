from flask import Flask, request, redirect, url_for, render_template
import requests
from bs4 import BeautifulSoup
app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')
@app.route('/check_seo', methods=['POST'])
def check_seo():
    url = request.form.get('url')

    seo_data = {
        "url": url,
        "title": "Not Found",
        "meta_description": "Not Found",

        "progress": 0,

        "checks": [],              # title checks
        "meta_checks": [],         # meta description checks
        "image_checks": [],        # image ALT checks

        "score": 0,
        "failed": 0,
        "warning": 0,
        "passed": 0
    }

    try:
        response = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        soup = BeautifulSoup(response.text, "html.parser")

        # ================= TITLE CHECK =================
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

        # ================= META DESCRIPTION CHECK =================
        # ================= META DESCRIPTION CHECK =================
        seo_data["meta_checks"] = []
        meta_score = 0

        meta_tag = soup.find("meta", attrs={"name": "description"})

        if meta_tag and meta_tag.get("content"):
            meta_desc = meta_tag.get("content").strip()
            seo_data["meta_description"] = meta_desc
            meta_length = len(meta_desc)

            # ---- Length Check (140–160 chars) ----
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

            # ---- CTA Check ----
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

        # ---- Final Meta Progress (0–100) ----
        seo_data["meta_progress"] = min(meta_score, 100)

        # ================= IMAGES (ALT TAG) CHECK =================
        # ================= IMAGES CHECK =================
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
        # ================= HEADINGS CHECK =================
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
        # ================= LINKS CHECK =================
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
        # ================= CANONICAL CHECK =================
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
        # ================= FAVICON CHECK =================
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
        # ================= HTTPS SECURITY CHECK =================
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
        # ================= XML SITEMAP CHECK =================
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
        # ================= ROBOTS.TXT CHECK =================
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

        # ================= FINAL SCORE =================
        seo_data["score"] = min(seo_data["progress"], 100)

    except Exception as e:
        seo_data["checks"].append({
            "status": "error",
            "message": f"Unable to fetch page: {str(e)}"
        })
        seo_data["failed"] += 1

    total = seo_data["failed"] + seo_data["warning"] + seo_data["passed"]
    if total == 0:
        total = 1

    seo_data["failed_percent"] = int((seo_data["failed"] / total) * 100)
    seo_data["warning_percent"] = int((seo_data["warning"] / total) * 100)
    seo_data["passed_percent"] = int((seo_data["passed"] / total) * 100)

    return render_template("results.html", seo_data=seo_data)

@app.route('/results')
def results():
    seo_data = {
        "title": "Tutorials Class | Online Tutorials for Beginners",
        "progress": 80,
        "checks": [
            {"status": "success", "message": "Perfect title length"},
            {"status": "success", "message": "No duplicate words"}
        ]
    }
    return render_template('results.html', seo_data=seo_data)
if __name__ == '__main__':
    app.run(debug=True)