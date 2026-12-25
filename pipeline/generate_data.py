"""Create SYNTHETIC exports that look like Google Ads, Meta Ads and HubSpot files.

The files contain realistic problems on purpose: duplicated rows, missing UTM tags
and campaign names written in different ways.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

DATA_FOLDER = Path(__file__).parents[1] / "data"
FIRST_DAY = date(2026, 7, 1)
LAST_DAY = date(2026, 11, 30)

# channel, campaign, daily budget ($), cost per click ($), click-to-lead rate, chance to win a deal
CAMPAIGNS = [
    ("google", "Brand_Search", 40, 0.90, 0.060, 0.30),
    ("google", "Generic_Search", 110, 2.60, 0.050, 0.18),
    ("google", "Winter_Sale", 70, 1.50, 0.055, 0.22),
    ("meta", "Retargeting", 45, 1.10, 0.060, 0.26),
    ("meta", "Lookalike", 90, 1.40, 0.040, 0.12),
    ("meta", "Video_Awareness", 80, 0.70, 0.015, 0.08),
]
# Campaigns that often come second, after a first visit from another ad
CLOSING_CAMPAIGNS = [("google", "Brand_Search"), ("meta", "Retargeting")]


def write_csv(file_name, rows):
    DATA_FOLDER.mkdir(exist_ok=True)
    with open(DATA_FOLDER / file_name, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{file_name}: {len(rows)} rows")


def add_duplicates(rows, share):
    """Repeat a few rows, as happens when an export is run twice."""
    return rows + random.sample(rows, int(len(rows) * share))


def messy_utm(channel, campaign):
    """Return (utm_source, utm_campaign) typed the way different people would type them."""
    if random.random() < 0.08:
        return "", ""  # the link had no UTM tag
    sources = ["google", "Google"] if channel == "google" else ["facebook", "fb", "instagram", "Meta"]
    spellings = [campaign, campaign.lower(), campaign.replace("_", "-"), f" {campaign.replace('_', ' ')}"]
    return random.choice(sources), random.choice(spellings)


def generate():
    random.seed(42)  # same data at every run
    google_rows, meta_rows, contacts, deals = [], [], [], []
    current_day = FIRST_DAY
    while current_day <= LAST_DAY:
        for campaign_id, (channel, campaign, budget, click_cost, lead_rate, win_rate) in enumerate(CAMPAIGNS, 1):
            spend = budget * random.uniform(0.7, 1.3)
            clicks = max(1, int(spend / (click_cost * random.uniform(0.85, 1.15))))
            impressions = clicks * random.randint(25, 60)
            if channel == "google":
                google_rows.append({
                    "date": current_day, "campaign_id": campaign_id, "campaign_name": campaign,
                    "impressions": impressions, "clicks": clicks,
                    "cost_micros": round(spend * 1_000_000),  # Google Ads reports millionths
                })
            else:
                meta_rows.append({
                    "date_start": current_day, "campaign_id": campaign_id, "campaign_name": campaign,
                    "impressions": impressions, "clicks": clicks, "spend": f"{spend:.2f}",
                })

            lead_count = sum(random.random() < lead_rate for _ in range(clicks))
            for _ in range(lead_count):
                contact_id = f"C{len(contacts) + 1:05d}"
                last_channel, last_campaign = channel, campaign
                if random.random() < 0.30:
                    last_channel, last_campaign = random.choice(CLOSING_CAMPAIGNS)
                first_source, first_campaign = messy_utm(channel, campaign)
                last_source, last_campaign_tag = messy_utm(last_channel, last_campaign)
                contacts.append({
                    "contact_id": contact_id, "created_date": current_day,
                    "first_utm_source": first_source, "first_utm_campaign": first_campaign,
                    "last_utm_source": last_source, "last_utm_campaign": last_campaign_tag,
                })
                if random.random() < 0.55:
                    deals.extend(create_deals(contact_id, current_day, win_rate / 0.55))
        current_day += timedelta(days=1)

    write_csv("google_ads.csv", add_duplicates(google_rows, 0.03))
    write_csv("meta_ads.csv", add_duplicates(meta_rows, 0.03))
    write_csv("hubspot_contacts.csv", add_duplicates(contacts, 0.02))
    write_csv("hubspot_deals.csv", deals)


def create_deals(contact_id, contact_day, win_probability):
    """A deal is exported once when it opens, then again when it closes."""
    rows = []
    won = random.random() < win_probability
    deal_count = 2 if won and random.random() < 0.15 else 1
    for deal_number in range(deal_count):
        deal_id = f"D{contact_id[1:]}-{deal_number + 1}"
        amount = round(random.lognormvariate(6.1, 0.5), 2)
        opened_at = datetime.combine(contact_day, datetime.min.time()) + timedelta(hours=9 + deal_number)
        closed_at = opened_at + timedelta(days=random.randint(2, 30) + 30 * deal_number)
        rows.append({"deal_id": deal_id, "contact_id": contact_id, "deal_stage": "open",
                     "amount": amount, "close_date": "", "updated_at": opened_at})
        if closed_at.date() <= LAST_DAY:
            rows.append({"deal_id": deal_id, "contact_id": contact_id,
                         "deal_stage": "closedwon" if won else "closedlost",
                         "amount": amount, "close_date": closed_at.date(), "updated_at": closed_at})
    return rows


if __name__ == "__main__":
    generate()
