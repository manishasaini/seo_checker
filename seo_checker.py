import requests
from bs4 import BeautifulSoup

def check_seo(url):
    try:
        # Send a GET request to the website
        response = requests.get(url)
        response.raise_for_status()  # Raise an error for bad responses (4xx or 5xx)

        # Parse the HTML content
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract the title tag
        title = soup.title.string if soup.title else "No title found"

        # Extract the meta description tag
        description_tag = soup.find('meta', attrs={'name': 'description'})
        description = description_tag['content'] if description_tag else "No meta description found"

        # Print the results
        print(f"Title: {title}")
        print(f"Description: {description}")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")

# Example usage
url = input("Enter the website URL: ")
check_seo(url)