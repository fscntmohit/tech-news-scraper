# Tech News Scraper

A Python-based web scraping tool that extracts technology news articles from **Hacker News** and converts them into structured datasets.
The scraper collects article metadata such as titles, URLs, authors, points, and comment counts across multiple pages and exports the results to **CSV and JSON formats** for further analysis.

---

## Features

* Scrapes technology news articles from Hacker News
* Extracts structured article metadata:

  * Title
  * URL
  * Rank
  * Author
  * Points
  * Number of comments
* Handles **multi-page scraping with pagination**
* Parses HTML using **BeautifulSoup**
* Automates page requests using **Requests**
* Cleans and processes data using **Pandas**
* Exports datasets to **CSV and JSON formats**

---

## Tech Stack

* **Python**
* **Requests**
* **BeautifulSoup**
* **Pandas**

---

## Project Structure

```
tech-news-scraper/
│
├── scraper.py
├── requirements.txt
├── README.md
└── output/
    ├── news_data.csv
    └── news_data.json
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/tech-news-scraper.git
cd tech-news-scraper
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Usage

Run the scraper:

```bash
python scraper.py
```

The script will:

1. Fetch Hacker News pages
2. Extract article metadata
3. Clean and process the data
4. Export structured datasets to the **output folder**

---

## Example Output

The scraper generates datasets containing:

| Rank | Title           | Author  | Points | Comments |
| ---- | --------------- | ------- | ------ | -------- |
| 1    | Example Article | user123 | 150    | 42       |

The output files are saved as:

```
output/news_data.csv
output/news_data.json
```

---

## Use Cases

* Learning web scraping techniques
* Building automation pipelines
* Generating datasets for data analysis
* Practicing data extraction from real-world websites

---

## Author

Mohit Yadav
Computer Science Undergraduate | Python Automation | Web Scraping

LinkedIn: https://linkedin.com/in/fascinate
