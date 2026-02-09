"""
Unit 8: AI Enrichment — Classify Return Reasons (FIXED)
Fix: Snowflake VARIANT null vs SQL NULL handling
"""

import os
import json
import time
import requests
import snowflake.connector
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

SNOWFLAKE_CONFIG = {
    "account": os.getenv("SNOWFLAKE_ACCOUNT"),
    "user": os.getenv("SNOWFLAKE_USER"),
    "password": os.getenv("SNOWFLAKE_PASSWORD"),
    "warehouse": "RETAIL_TRANSFORM_WH",
    "role": os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
}

VALID_CATEGORIES = [
    "sizing_issue", "damaged_in_shipping", "misleading_listing",
    "defective_product", "changed_mind", "other",
]

BATCH_PROMPT_TEMPLATE = """You are a retail return reason classifier.

Classify each return reason into EXACTLY ONE category:
- sizing_issue
- damaged_in_shipping
- misleading_listing
- defective_product
- changed_mind
- other

Rules:
- Return ONLY a JSON array of category labels in the same order.
- No explanation, just the JSON array.

Return reasons:
{reasons_json}

JSON array of categories:"""

SINGLE_PROMPT = """Classify this return reason into exactly one category: sizing_issue, damaged_in_shipping, misleading_listing, defective_product, changed_mind, other.
Return ONLY the category label.

Return reason: "{reason_text}"

Category:"""


def call_openrouter(prompt: str, retries: int = 3) -> str:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "google/gemini-2.0-flash-001",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.0,
    }
    for attempt in range(retries):
        try:
            resp = requests.post(OPENROUTER_BASE_URL, headers=headers, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception as e:
            if attempt < retries - 1:
                wait = 2 ** attempt
                print(f"    Retry {attempt+1}/{retries} after {wait}s: {e}")
                time.sleep(wait)
            else:
                raise e


def classify_single(reason_text: str) -> str:
    prompt = SINGLE_PROMPT.format(reason_text=reason_text)
    result = call_openrouter(prompt).strip().lower().strip('"').strip("'")
    return result if result in VALID_CATEGORIES else "other"


def classify_batch(reasons: list[str]) -> list[str]:
    reasons_json = json.dumps(reasons, indent=2)
    prompt = BATCH_PROMPT_TEMPLATE.format(reasons_json=reasons_json)
    result = call_openrouter(prompt)
    try:
        cleaned = result.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0]
        categories = json.loads(cleaned)
        return [c.strip().lower() if c.strip().lower() in VALID_CATEGORIES else "other" for c in categories]
    except (json.JSONDecodeError, TypeError):
        print("    Batch parse failed, falling back to individual")
        return [classify_single(r) for r in reasons]


def main():
    print("=" * 60)
    print("RETAIL DATA PIPELINE — AI ENRICHMENT (FIXED)")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    if not OPENROUTER_API_KEY:
        print("❌ OPENROUTER_API_KEY not set in .env")
        return

    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    print(f"✅ Connected to Snowflake")

    # FIXED QUERY: Use TYPEOF to detect VARIANT NULL_VALUE
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            raw_data:return_id::STRING AS return_id,
            raw_data:return_reason_text::STRING AS return_reason_text
        FROM RETAIL_RAW.RETURNS.RETURNS_RAW
        WHERE TYPEOF(raw_data:return_reason_category) = 'NULL_VALUE'
           OR raw_data:return_reason_category::STRING IN ('null', '')
    """)
    returns = [{"return_id": row[0], "return_reason_text": row[1]} for row in cursor.fetchall()]
    cursor.close()

    print(f"\nFound {len(returns)} unclassified returns")

    if not returns:
        print("Nothing to classify. Done!")
        conn.close()
        return

    BATCH_SIZE = 10
    classified_count = 0
    category_counts = {}
    start_time = time.time()

    print(f"Classifying in batches of {BATCH_SIZE}...")
    print(f"{'─' * 50}")

    for i in range(0, len(returns), BATCH_SIZE):
        batch = returns[i:i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        total_batches = -(-len(returns) // BATCH_SIZE)

        reason_texts = [r["return_reason_text"] for r in batch]

        try:
            categories = classify_batch(reason_texts)

            for record, category in zip(batch, categories):
                cursor = conn.cursor()
                # FIXED UPDATE: Use proper VARIANT string replacement
                cursor.execute("""
                    UPDATE RETAIL_RAW.RETURNS.RETURNS_RAW
                    SET raw_data = OBJECT_INSERT(
                        OBJECT_DELETE(raw_data, 'return_reason_category'),
                        'return_reason_category',
                        TO_VARIANT(%s)
                    )
                    WHERE raw_data:return_id::STRING = %s
                """, (category, record["return_id"]))
                cursor.close()

                category_counts[category] = category_counts.get(category, 0) + 1
                classified_count += 1

            sample = list(zip(reason_texts[:2], categories[:2]))
            print(f"  Batch {batch_num}/{total_batches}: ✅ {len(batch)} classified")
            for text, cat in sample:
                print(f"    \"{text[:50]}...\" → {cat}")

        except Exception as e:
            print(f"  Batch {batch_num}/{total_batches}: ❌ ERROR — {e}")
            continue

        time.sleep(0.5)

    elapsed = int(time.time() - start_time)

    print(f"\n{'=' * 60}")
    print(f"AI ENRICHMENT COMPLETE")
    print(f"  Classified: {classified_count}/{len(returns)} returns")
    print(f"  Duration: {elapsed}s")
    print(f"\n  Category Distribution:")
    for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
        pct = count / max(classified_count, 1) * 100
        bar = "█" * int(pct / 3)
        print(f"    {cat:25s} {count:4d} ({pct:5.1f}%) {bar}")

    # Log
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO RETAIL_RAW.METADATA.PIPELINE_RUNS
            (run_date, stage, status, records_loaded, duration_sec)
        VALUES (CURRENT_TIMESTAMP(), 'AI_ENRICHMENT', 'SUCCESS', %s, %s)
    """, (classified_count, elapsed))
    cursor.close()

    conn.close()

    print(f"\n{'─' * 50}")
    print(f"Next: Run these commands:")
    print(f"  cd ..\\dbt_retail")
    print(f"  dbt run --select fact_returns_classified")
    print(f"\nThen verify in Snowflake:")
    print(f"  SELECT return_reason_category, COUNT(*) AS count")
    print(f"  FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_RETURNS_CLASSIFIED")
    print(f"  WHERE is_classified = TRUE")
    print(f"  GROUP BY 1 ORDER BY 2 DESC;")
    print(f"\n✅ Done!")


if __name__ == "__main__":
    main()
