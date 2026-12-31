#!/usr/bin/env python3
"""Fail-closed validation for imported Islamic Foundation Ramadan rows."""
import json
import re
from datetime import date, timedelta
from pathlib import Path

DATA = Path("source/fatiha_android/assets/data/ramadan/1448.json")
EXPECTED_DISTRICTS = {
    "ঢাকা", "গাজীপুর", "নারায়ণগঞ্জ", "নরসিংদী", "মানিকগঞ্জ", "মুন্সীগঞ্জ", "মাদারীপুর", "শরীয়তপুর", "গোপালগঞ্জ", "ফরিদপুর", "রাজবাড়ী", "টাঙ্গাইল", "কিশোরগঞ্জ",
    "চট্টগ্রাম", "কক্সবাজার", "কুমিল্লা", "ব্রাহ্মণবাড়িয়া", "চাঁদপুর", "ফেনী", "নোয়াখালী", "লক্ষ্মীপুর", "রাঙামাটি", "খাগড়াছড়ি", "বান্দরবান",
    "রাজশাহী", "নাটোর", "নওগাঁ", "চাঁপাইনবাবগঞ্জ", "পাবনা", "সিরাজগঞ্জ", "বগুড়া", "জয়পুরহাট",
    "খুলনা", "বাগেরহাট", "সাতক্ষীরা", "যশোর", "নড়াইল", "মাগুরা", "ঝিনাইদহ", "কুষ্টিয়া", "চুয়াডাঙ্গা", "মেহেরপুর",
    "বরিশাল", "পটুয়াখালী", "ভোলা", "বরগুনা", "ঝালকাঠি", "পিরোজপুর",
    "সিলেট", "মৌলভীবাজার", "হবিগঞ্জ", "সুনামগঞ্জ",
    "রংপুর", "দিনাজপুর", "কুড়িগ্রাম", "গাইবান্ধা", "লালমনিরহাট", "নীলফামারী", "পঞ্চগড়", "ঠাকুরগাঁও",
    "ময়মনসিংহ", "জামালপুর", "শেরপুর", "নেত্রকোনা",
}
TIME = re.compile(r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
payload = json.loads(DATA.read_text(encoding="utf-8"))
assert payload["hijri_year"] == 1448
assert payload["gregorian_year"] == 2027
assert payload["timezone"] == "Asia/Dhaka"
assert payload["authority"] == "Islamic Foundation Bangladesh"
assert payload["source"]["verification_status"] == "verified"
assert len(payload["source"]["documents"]) == 8
districts = payload["districts"]
assert isinstance(districts, list) and districts, "No reviewed district data imported"
names = [d["district_name_bn"] for d in districts]
assert len(names) == len(set(names)), "Duplicate district records"
assert set(names) <= EXPECTED_DISTRICTS, "Unknown district name in dataset"
for district in districts:
    assert district.get("reviewed") is True, f"District not reviewed: {district.get('district_name_bn')}"
    rows = district["days"]
    assert len(rows) == 30, f"{district['district_name_bn']}: expected 30 days"
    for i, row in enumerate(rows, 1):
        assert row.get("reviewed") is True, f"Unreviewed day {i}: {district['district_name_bn']}"
        assert row["ramadan_day"] == i, f"Incorrect day sequence: {district['district_name_bn']}"
        assert date.fromisoformat(row["gregorian_date"]) == date(2027, 2, 9) + timedelta(days=i - 1)
        for field in ("sehri_end", "fajr_adhan", "iftar"):
            assert TIME.fullmatch(row[field]), f"Invalid {field} on {district['district_name_bn']} day {i}"
        assert isinstance(row.get("source_page"), int) and row["source_page"] > 0
missing = sorted(EXPECTED_DISTRICTS - set(names))
print(f"Verified district datasets: {len(names)}/64; reviewed daily rows: {len(names) * 30}/1920")
print("Remaining districts:", ", ".join(missing))
