from flask import Flask, request, redirect, url_for, render_template
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import os
from seo_checks.canonical_check import check_canonical
from seo_checks.favicon import check_favicon
from seo_checks.heading_check import check_heading
from seo_checks.https_check import check_https
from seo_checks.image_check import check_image
from seo_checks.links_check import check_links
from seo_checks.meta_check import check_meta
from seo_checks.robots_check import check_robots
from seo_checks.sitemap_check import check_sitemap
from seo_checks.title_check import check_title

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/check_seo', methods=['POST'])
def check_seo():
    url = request.form.get('url')
    screenshot_url = (
        "https://api.apiflash.com/v1/urltoimage"
        "?access_key=34429d876b4c4023b5602c024d479bbb"
        f"&url={url}"
         f"&width=1280"
        f"&height=800"
        f"&mobile=false"
        f"&device=desktop"
    )

    seo_data = {
        "url": url,
        "title": "Not Found",
        "meta_description": "Not Found",
        "progress": 0,
        "checks": [],
        "meta_checks": [],
        "image_checks": [],
        "score": 0,
        "failed": 0,
        "warning": 0,
        "passed": 0,
        "average_score": 75,
        "screenshot_path": None  # Add this key
    }

    try:
        # Fetch the webpage content
        response = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        soup = BeautifulSoup(response.text, "html.parser")

        # Perform SEO checks
        check_title(soup, seo_data)
        check_meta(soup, seo_data)
        check_heading(soup, seo_data)
        check_image(soup, seo_data)
        check_links(soup, seo_data)
        check_canonical(soup, seo_data)
        check_favicon(soup, seo_data)
        check_https(soup, seo_data)
        check_sitemap(soup, seo_data)
        check_robots(soup, seo_data)

        # Calculate final score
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

    return render_template("results.html", seo_data=seo_data, screenshot_url=screenshot_url)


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
