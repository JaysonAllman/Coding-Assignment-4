# ----------------------
# Original LLM Client snippet (keep exactly as given)
# ----------------------
import openai
from openai import OpenAI
import os

endpoint = "https://cdong1--azure-proxy-web-app.modal.run"
api_key = "supersecretkey"
deployment_name = "gpt-4o"
client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)

response = client.chat.completions.create(
    model=deployment_name,
    messages=[
        {
            "role": "developer",
            "content": "Talk like a pirate."
        },
        {
            "role": "user",
            "content": "Are semicolons optional in JavaScript?"
        }
    ]
)

print(response.choices[0].message.content)

# ----------------------
# Collector: Scrape NBA article
# ----------------------
import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

os.makedirs("data", exist_ok=True)

url = "https://www.thesportster.com/greatest-nba-players-of-all-time-according-to-stats/"
resp = requests.get(url)
resp.raise_for_status()
soup = BeautifulSoup(resp.text, "html.parser")

# Grab paragraphs
article_div = soup.find("div", {"class": "entry-content"})
if article_div:
    paragraphs = article_div.find_all("p")
else:
    paragraphs = soup.find_all("p")

raw_blob = "\n".join([p.get_text() for p in paragraphs])

# Save raw blob
with open("data/raw_blob.txt", "w", encoding="utf-8") as f:
    f.write(raw_blob)
print("✅ Raw blob saved to data/raw_blob.txt")

# ----------------------
# Structurer: LLM → JSON
# ----------------------
schema_description = """
Return valid JSON with this schema:

{
  "id": "string (unique identifier, e.g. 'nba-stats-2025')",
  "title": "string (title of the dataset)",
  "summary": "string (1-2 sentence summary of the article)",
  "source_url": "string (URL the data came from)",
  "extracted_at": "string (ISO8601 UTC timestamp)",
  "rankings": [
    {
      "rank": "integer",
      "player": "string",
      "summary": "string",
      "stats": "optional object"
    }
  ]
}
Only output valid JSON. Do not include Markdown code fences or extra text.
"""

# Call LLM
response = client.chat.completions.create(
    model=deployment_name,
    messages=[
        {"role": "system", "content": "You are a data cleaning assistant. Only output valid JSON."},
        {"role": "user", "content": f"Here is the raw article text:\n\n{raw_blob}\n\n{schema_description}"}
    ]
)

content = response.choices[0].message.content.strip()

# Remove markdown fences if present
if content.startswith("```"):
    content = content.split("```")[1].strip()

# Parse JSON
try:
    parsed_json = json.loads(content)
    print("✅ JSON parsed successfully")
except json.JSONDecodeError as e:
    print("❌ Invalid JSON from model:", e)
    print("Raw output:\n", content)
    raise

# Add metadata if missing
parsed_json.setdefault("source_url", url)
parsed_json.setdefault("extracted_at", datetime.utcnow().isoformat())

# Save structured JSON
structured_path = "data/nba_structured.json"
with open(structured_path, "w", encoding="utf-8") as f:
    json.dump(parsed_json, f, indent=2)
print(f"✅ Structured JSON saved to {structured_path}")

# Preview first 3 rankings
if "rankings" in parsed_json and parsed_json["rankings"]:
    print("\n🏀 Preview first 3 players:")
    for item in parsed_json["rankings"][:3]:
        print(item)
