# Boericke Materia Medica Scraper

A Python web scraper for extracting structured remedy data from the Boericke Homeopathic Materia Medica website.

The scraper collects remedy information from A–Z remedy pages and stores the extracted data in structured JSON format.

---

# Features

* Scrapes all remedy pages from A–Z
* Extracts:

  * Abbreviation
  * Full remedy name
  * Common name
  * General description
  * Remedy sections
  * Relationships
* Saves output in JSON format
* Resumable scraping support
* Failed URL logging
* Progress tracking
* Request delay for respectful scraping
* Modular and maintainable code structure

---

# Project Structure

```text
boericke-scraper/
├── scraper.py
├── requirements.txt
├── README.md
├── boericke_remedies.json
├── sample_output.json
└── failed_urls.txt
```

---

# Requirements

* Python 3.9+
* Internet connection

---

# Installation

## 1. Clone Repository

```bash
git clone <boericke-scraper>
cd boericke-scraper
```

---

## 2. Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running the Scraper

Run the scraper using:

```bash
python scraper.py
```

---

# Output Files

## boericke_remedies.json

Contains the full scraped dataset for all remedies.

---

## sample_output.json

Contains a small sample of scraped remedies for evaluation.

---

## failed_urls.txt

Stores URLs that failed during scraping.

---

# JSON Schema

Each remedy is stored in the following structure:

```json
{
    "abbreviation": "ACON.",
    "full_name": "ACONITUM NAPELLUS",
    "common_name": "Monkshood",
    "source_url": "http://example.com",
    "letter": "A",
    "general": "General description...",
    "sections": {
        "Head": "Head symptoms...",
        "Stomach": "Stomach symptoms..."
    },
    "relationships": "Related remedies..."
}
```

---

# Technical Details

* HTTP requests handled using `requests`
* HTML parsing using `BeautifulSoup4`
* JSON serialization using Python standard library
* Delay between requests implemented using `time.sleep()`
* Error handling implemented with try/except blocks
* Resumable scraping implemented using existing JSON data

---

# Notes

* Some remedy pages have inconsistent formatting.
* Failed pages are logged automatically.
* The scraper skips already scraped URLs when rerun.

---

# Future Improvements

Optional enhancements:

* Potency extraction
* Keyword extraction
* MongoDB upload support
* Improved defensive parsing

---

# Disclaimer

This scraper is intended for educational and research purposes only.

Please respect the target website and avoid excessive request rates.
