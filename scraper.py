import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/114.0.0.0 Safari/537.36"
}

all_data = []

for page in range(1, 6):

    # stop when 50 companies are collected
    if len(all_data) >= 50:
        break

    url = f"https://www.ambitionbox.com/list-of-companies?page={page}"
    print(f"scraping page {page}...")

    try:
        res = requests.get(url, headers=headers, timeout=10)
    except:
        print("request failed, skipping page")
        continue

    if res.status_code != 200:
        print(f"got status {res.status_code}, skipping")
        continue

    soup = BeautifulSoup(res.text, "lxml")
    cards = soup.find_all("div", class_="companyCardWrapper")

    if not cards:
        print("no cards found on this page")
        continue

    for card in cards:

        # stop exactly at 50
        if len(all_data) >= 50:
            break

        try:
            h2 = card.find("h2")
            name = h2.text.strip() if h2 else "N/A"

            atag = card.find("a", href=True)
            if not atag:
                continue

            link = atag["href"]
            if not link.startswith("http"):
                link = "https://www.ambitionbox.com" + link

            # print(link)

            det_res = requests.get(link, headers=headers, timeout=10)
            if det_res.status_code != 200:
                continue

            d = BeautifulSoup(det_res.text, "lxml")

            try:
                rating = d.find("span", attrs={"data-testid": "overallRating"}).text.strip()
            except:
                rating = "N/A"

            try:
                reviews = d.find("span", string=lambda x: x and "Reviews" in x).text.strip()
            except:
                reviews = "N/A"

            try:
                industry = d.find("a", href=lambda x: x and "/industry/" in x).text.strip()
            except:
                industry = "N/A"

            try:
                desc_div = d.find("div", class_="companyDescription")
                description = desc_div.text.strip() if desc_div else "N/A"
            except:
                description = "N/A"

            work_life = "N/A"
            sal = "N/A"
            job_sec = "N/A"

            for div in d.find_all("div"):
                txt = div.text.strip()
                if "Work Life Balance" in txt and work_life == "N/A":
                    work_life = txt
                if "Salary & Benefits" in txt and sal == "N/A":
                    sal = txt
                if "Job Security" in txt and job_sec == "N/A":
                    job_sec = txt

            all_data.append({
                "Company Name": name,
                "Profile URL": link,
                "Overall Rating": rating,
                "Total Reviews": reviews,
                "Industry": industry,
                "Description": description,
                "Work Life Balance": work_life,
                "Salary & Benefits": sal,
                "Job Security": job_sec
            })

            print(f"  -> {name} done")
            time.sleep(2)

        except Exception as e:
            print(f"error: {e}")
            continue

print(f"\ndone. total: {len(all_data)}")

df = pd.DataFrame(all_data)
df.to_csv("ambitionbox_companies.csv", index=False)
print("saved to ambitionbox_companies.csv")
