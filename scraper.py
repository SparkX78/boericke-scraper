import time 
import os 
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import re
import json

BASE_URL = "http://homeoint.org/books/boericmm/"


def clean_text(text: str) -> str:

    """ 
    Clean whitespace and normalize text. 

    """

    text = re.sub(r"\s+", " ", text)

    return text.strip()

def extract_potencies(text: str) -> List[str]:

        """
        Extract potency mentions from remedy text.
        """

        pattern = r"\b\d+(?:x|c|m)?\b"

        matches = re.findall(pattern, text.lower())

        return list(set(matches))

def fetch_letter_page(letter: str) -> Optional[str] :

    """ 
    Fetch HTML content for a remedy letter page.
    
    """

    url = BASE_URL + f"{letter}.htm"

    
    try:

        response = requests.get(url, timeout=10)

        response.raise_for_status()


    except Exception as e:

        with open("failed_urls.txt", "a") as file:

            file.write(f"{url} - {str(e)}\n")

        print(f"Failed: {url}")

        return None





    return response.text


def parse_remedy_links(html: str, letter: str) -> List[Dict]:

    """ 
    Extract remedy abbreviations and URLs from a letter index page.
    
    """

    soup = BeautifulSoup(html, "lxml")

    links = soup.find_all("a")

    remedies = []

    for link in links:

        href = link.get("href")

        if href and href.startswith(f"{letter}/"):

            remedy = {
                "abbreviation": link.text.strip().upper(),
                "url": BASE_URL + href
            }

            remedies.append(remedy)

    return remedies


def scrape_remedy_page(remedy: Dict, letter: str) -> Optional[Dict]:

    """ 
    Scrape and structure data from an individual remedy page.
    
    """

    try:

        response = requests.get(remedy["url"], timeout=10)

        response.raise_for_status()

    
    except Exception as e:

        with open("failed_urls.txt", "a") as file:

            file.write(f"{remedy['url']} - {str(e)}\n")

        print(f"Failed: {remedy['url']}")

        return None



    soup = BeautifulSoup(response.text, "lxml")



    text = soup.get_text("\n")

    lines = [
        clean_text(line)
        for line in text.split("\n")
        if clean_text(line)
    ]

    # -----------------------------------
    # BASIC FIELD EXTRACTION
    # -----------------------------------

    full_name = lines[5]

    common_name = lines[6]

    # -----------------------------------
    # GENERAL DESCRIPTION
    # -----------------------------------

    general_lines = []

    first_section_index = None

    for i, line in enumerate(lines):

        if ".--" in line:
            first_section_index = i
            break

    if first_section_index:

        general_lines = lines[7:first_section_index]

    general = " ".join(general_lines)

    # -----------------------------------
    # SECTION PARSING
    # -----------------------------------

    sections = {}

    current_section = None

    
    if first_section_index is None:
        return None



    for line in lines[first_section_index:]:

        if ".--" in line:

            section_name = line.split(".--")[0]

            current_section = section_name

            sections[current_section] = ""

        else:

            if current_section:

                sections[current_section] += " " + line

    # -----------------------------------
    # CLEAN SECTION TEXT
    # -----------------------------------

    for key in sections:

        sections[key] = clean_text(sections[key])

        
    



    # -----------------------------------
    # RELATIONSHIPS
    # -----------------------------------

    relationships = None

    dose_text = sections.get("Dose", "")

    potencies = extract_potencies(dose_text)

    if "Relationship" in sections:

        relationships = sections["Relationship"]

        del sections["Relationship"]

    # -----------------------------------
    # FINAL RESULT
    # -----------------------------------

    result = {
        "abbreviation": remedy["abbreviation"],
        "full_name": full_name,
        "common_name": common_name,
        "source_url": remedy["url"],
        "letter": letter.upper(),
        "general": general,
        "sections": sections,
        "potencies": potencies,
        "relationships": relationships
    }

    return result


def save_output(data: List[Dict]) -> None:

    """ 
    Save scraped remedy data into a JSON file.
    
    """
    with open("boericke_remedies.json", "w", encoding="utf-8") as file: 
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_existing_data() -> List[Dict]:

    """
    Load existing scraped remedy data if JSON file already exists.
    """

    if os.path.exists("boericke_remedies.json"):

        with open("boericke_remedies.json", "r", encoding="utf-8") as file:

            return json.load(file)

    return []



letters = [chr(i) for i in range(ord('a'), ord('z') + 1)]

restart = input(
    "Do you want to restart scraping from scratch? (y/n): "
).lower()

if restart == "y":

    if os.path.exists("boericke_remedies.json"):

        os.remove("boericke_remedies.json")

    if os.path.exists("sample_output.json"):

        os.remove("sample_output.json")

    if os.path.exists("failed_urls.txt"):

        os.remove("failed_urls.txt")

    print("\nOld scraping data deleted.")

    print("Starting fresh scrape...\n")


# -----------------------------------
# MAIN EXECUTION
# -----------------------------------





all_remedies = load_existing_data()


if all_remedies:

    print(
        f"\nFound existing dataset with "
        f"{len(all_remedies)} remedies."
    )

    print("Resume mode activated.\n")

else:

    print("\nNo existing dataset found.")

    print("Starting fresh scraping.\n")



scraped_urls = { 
                    remedy["source_url"] 

                    for remedy in all_remedies 
                }



for letter in letters:

    print(f"\nScraping letter: {letter.upper()}")

    html = fetch_letter_page(letter)

    if not html:
        continue

    remedies = parse_remedy_links(html, letter)

    total = len(remedies)

    for index, remedy in enumerate(remedies, start=1):

        if remedy["url"] in scraped_urls: 
            print(f"Skipping already scraped: {remedy['abbreviation']}") 
            continue

        if remedy["abbreviation"] == "ABIES-C": 
            remedy["url"] = "http://invalid-url-test.com"

        result = scrape_remedy_page(remedy, letter)

        time.sleep(0.7)

        if result:

            all_remedies.append(result)

            save_output(all_remedies)

            
            with open("sample_output.json", "w", encoding="utf-8") as file:

                json.dump(all_remedies[:5], file, indent=4, ensure_ascii=False)



            scraped_urls.add(result["source_url"])

            print(
                f"[{letter.upper()}] Scraped {index}/{total} - {result['full_name']}"
            )
            

save_output(all_remedies)

print("\nJSON file created successfully.")



