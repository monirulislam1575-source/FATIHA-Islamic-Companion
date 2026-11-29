from pathlib import Path

p = Path("source/fatiha_android")
assert (p / "pubspec.yaml").is_file(), "Flutter source missing"

# Model field (backward-compatible default for existing content).
f = p / "lib/models/islamic_content.dart"
s = f.read_text()
s = s.replace("  final String meaningBn;\n", "  final String meaningBn;\n  final String fadilatBn;\n", 1)
s = s.replace("    this.meaningBn = '',\n", "    this.meaningBn = '',\n    this.fadilatBn = '',\n", 1)
s = s.replace("'meaning_bn': meaningBn, 'source_reference': sourceReference,", "'meaning_bn': meaningBn, 'fadilat_bn': fadilatBn, 'source_reference': sourceReference,", 1)
s = s.replace("    meaningBn: map['meaning_bn'] as String? ?? '',\n", "    meaningBn: map['meaning_bn'] as String? ?? '',\n    fadilatBn: map['fadilat_bn'] as String? ?? '',\n", 1)
assert "fadilatBn" in s
f.write_text(s)

# SQLite v4 adds one nullable-compatible text field; old user data is retained.
f = p / "lib/data/local_database.dart"
s = f.read_text().replace("static const _version = 3;", "static const _version = 4;", 1)
s = s.replace("          meaning_bn TEXT NOT NULL DEFAULT '',\n", "          meaning_bn TEXT NOT NULL DEFAULT '',\n          fadilat_bn TEXT NOT NULL DEFAULT '',\n", 1)
anchor = """        if (oldVersion < 2) {
          await db.execute("ALTER TABLE islamic_content ADD COLUMN audio_url TEXT NOT NULL DEFAULT ''");
          await db.execute("ALTER TABLE islamic_content ADD COLUMN audio_local_path TEXT NOT NULL DEFAULT ''");
          await db.execute("ALTER TABLE islamic_content ADD COLUMN audio_license_note TEXT NOT NULL DEFAULT ''");
        }"""
assert anchor in s
s = s.replace(anchor, anchor + """
        if (oldVersion < 4) {
          await db.execute("ALTER TABLE islamic_content ADD COLUMN fadilat_bn TEXT NOT NULL DEFAULT ''");
        }""", 1)
f.write_text(s)

# Show Fadilat on cards and allow Add/Edit.
f = p / "lib/screens/dua_amal_screen.dart"
s = f.read_text()
anchor = "    if (item.meaningBn.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 8), child: Text('অর্থ: ${item.meaningBn}')),\n"
assert anchor in s
s = s.replace(anchor, anchor + "    if (item.fadilatBn.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 8), child: Text('ফযিলত: ${item.fadilatBn}', style: const TextStyle(fontSize: 13, color: FatihaColors.emerald))),\n", 1)
s = s.replace("      'meaning': TextEditingController(text: x?.meaningBn ?? ''),\n", "      'meaning': TextEditingController(text: x?.meaningBn ?? ''),\n      'fadilat': TextEditingController(text: x?.fadilatBn ?? ''),\n", 1)
s = s.replace("_field('meaning', 'বাংলা অর্থ', lines: 3), _field('source', 'সূত্র/রেফারেন্স'),", "_field('meaning', 'বাংলা অর্থ', lines: 3), _field('fadilat', 'ফযিলত (নির্ভরযোগ্য সূত্রসহ)', lines: 3),\n      _field('source', 'সূত্র/রেফারেন্স'),", 1)
s = s.replace("meaningBn: v('meaning'),\n", "meaningBn: v('meaning'), fadilatBn: v('fadilat'),\n", 1)
assert "fadilatBn: v('fadilat')" in s
f.write_text(s)

# Search also covers Fadilat text.
f = p / "lib/repositories/content_repository.dart"
s = f.read_text()
s = s.replace("OR meaning_bn LIKE ? OR category LIKE ?", "OR meaning_bn LIKE ? OR fadilat_bn LIKE ? OR category LIKE ?", 1)
s = s.replace("args.addAll([q, q, q, q, q, q]);", "args.addAll([q, q, q, q, q, q, q]);", 1)
f.write_text(s)

# Carefully sourced virtue notes for all 15 bundled records.
virtues = {
"ঘুমানোর দোয়া": "ঘুমকে মৃত্যুর সঙ্গে এবং জাগরণকে পুনরুজ্জীবনের সঙ্গে স্মরণ করিয়ে আল্লাহর কাছে আত্মসমর্পণ শেখায়। এই বর্ণনায় আলাদা নির্দিষ্ট সওয়াবের কথা নেই। (সহিহ আল-বুখারি ৬৩২৪)",
"ঘুম থেকে জাগার দোয়া": "জাগরণের পর আল্লাহর প্রশংসা ও পুনরুত্থানের স্মরণ করায়। এই বর্ণনায় আলাদা নির্দিষ্ট সওয়াবের কথা নেই। (সহিহ আল-বুখারি ৬৩২৪)",
"সাইয়্যিদুল ইস্তিগফার": "নবী ﷺ একে শ্রেষ্ঠ ইস্তিগফার বলেছেন। সকালে দৃঢ় বিশ্বাসে পড়ে সন্ধ্যার আগে বা রাতে পড়ে সকাল হওয়ার আগে মারা গেলে জান্নাতের সুসংবাদ এসেছে। (সহিহ আল-বুখারি ৬৩০৬)",
"প্রতি ফরজ নামাজের পর তাসবিহ": "ফরজ নামাজের পর এই তাসবিহ পাঠে গুনাহ ক্ষমার সুসংবাদ এসেছে—যদিও তা সমুদ্রের ফেনার মতো অধিক হয়। (সহিহ মুসলিম ৫৯৭a)",
"মসজিদে প্রবেশের দোয়া": "এটি আল্লাহর রহমত প্রার্থনার দোয়া; এই বাক্যের জন্য আলাদা নির্দিষ্ট সওয়াবের পরিমাণ বর্ণিত হয়নি। (সহিহ মুসলিম ৭১৩a)",
"মসজিদ থেকে বের হওয়ার দোয়া": "এটি আল্লাহর অনুগ্রহ প্রার্থনার দোয়া; এই বাক্যের জন্য আলাদা নির্দিষ্ট সওয়াবের পরিমাণ বর্ণিত হয়নি। (সহিহ মুসলিম ৭১৩a)",
"খাবার শুরু করার আগে": "খাবারের শুরুতে আল্লাহর নাম নিলে শয়তান সেই খাবারে অংশ নিতে পারে না—এ মর্মে সহিহ বর্ণনা রয়েছে। (সহিহ মুসলিম ২০১৮)",
"খাবার শেষে আল্লাহর প্রশংসা": "খাবার বা পানীয়ের পর আল্লাহর প্রশংসা করলে আল্লাহ তাঁর বান্দার প্রতি সন্তুষ্ট হন—এ সুসংবাদ এসেছে। (সহিহ মুসলিম ২৭৩৪)",
"অজু শেষে শাহাদাতের দোয়া": "সুন্দরভাবে অজু করে এই শাহাদাত পাঠকারীর জন্য জান্নাতের আটটি দরজা খুলে দেওয়ার সুসংবাদ এসেছে। (সহিহ মুসলিম ২৩৪)",
"ঘর থেকে বের হওয়ার দোয়া": "এই দোয়া পড়ে বের হলে তাকে হিদায়াত, যথেষ্টতা ও সুরক্ষার সুসংবাদ দেওয়া হয় এবং শয়তান দূরে সরে যায়। (সুনান আবু দাউদ ৫০৯৫; জামে আত-তিরমিজি ৩৪২৬)",
"ঘরে প্রবেশের সালাম": "কুরআনে ঘরে প্রবেশের সময় বরকতময় ও পবিত্র সালাম জানাতে নির্দেশ দেওয়া হয়েছে; আয়াতে আলাদা নির্দিষ্ট সংখ্যার সওয়াব নেই। (সূরা আন-নূর ২৪:৬১)",
"যানে আরোহণের সময় সফরের দোয়া": "বাহনকে অনুগত করে দেওয়ার জন্য আল্লাহর পবিত্রতা ঘোষণা ও তাঁর কাছে প্রত্যাবর্তনের কথা স্মরণ করায়; আলাদা নির্দিষ্ট সওয়াবের পরিমাণ উল্লেখ নেই। (সূরা আয-যুখরুফ ৪৩:১৩–১৪)",
"দুশ্চিন্তা ও দুঃখ থেকে আশ্রয়ের দোয়া": "নবী ﷺ দুশ্চিন্তা, দুঃখ, অক্ষমতা, অলসতা ও ঋণের ভারসহ নানা অনিষ্ট থেকে আল্লাহর আশ্রয় চাইতেন; নির্দিষ্ট সংখ্যক পাঠের পুরস্কার বর্ণিত হয়নি। (সহিহ আল-বুখারি ৬৩৬৯)",
"হাঁচি দেওয়ার পর আল্লাহর প্রশংসা": "হাঁচিদাতা আল্লাহর প্রশংসা করলে শ্রোতার জন্য তার জবাবে দোয়া করার সুন্নাহ প্রতিষ্ঠিত হয়। (সহিহ আল-বুখারি ৬২২৪)",
"অসুস্থ ব্যক্তির জন্য শিফার দোয়া": "এটি অসুস্থ ব্যক্তির জন্য নবী ﷺ-এর শেখানো শিফার দোয়া। বর্ণনায় নির্দিষ্ট সংখ্যক পাঠ বা নিশ্চিত ফলের সময়সীমা বলা হয়নি। (সহিহ আল-বুখারি ৫৭৪৩; সহিহ মুসলিম ২১৯১)",
}
f = p / "lib/data/daily_adhkar_seed.dart"
s = f.read_text()
for title, virtue in virtues.items():
    needle = "      'title_bn': '" + title + "',\n"
    assert needle in s, "Missing seed record: " + title
    s = s.replace(needle, needle + "      'fadilat_bn': '" + virtue + "',\n", 1)

# Match legacy rows by title only: older versions may format source references differently.
s = s.replace("where: 'title_bn = ? AND source_reference = ?',", "where: 'title_bn = ?',", 1)
s = s.replace("whereArgs: [item['title_bn'], item['source_reference']],", "whereArgs: [item['title_bn']],", 1)

old = """    if (existing.isEmpty) {
      await db.insert('islamic_content', {
        ...item,
        'is_favorite': 0,
        'audio_url': '',
        'audio_local_path': '',
        'audio_license_note': '',
      });
    }"""
new = """    if (existing.isEmpty) {
      await db.insert('islamic_content', {
        ...item,
        'is_favorite': 0,
        'audio_url': '',
        'audio_local_path': '',
        'audio_license_note': '',
      });
    } else if ((item['fadilat_bn'] ?? '').isNotEmpty) {
      await db.update('islamic_content', {'fadilat_bn': item['fadilat_bn']},
        where: 'title_bn = ? AND (fadilat_bn IS NULL OR fadilat_bn = ?)',
        whereArgs: [item['title_bn'], '']);
    }"""
assert old in s, "Seed insertion block changed; refusing unsafe update"
s = s.replace(old, new, 1)
f.write_text(s)
print("Applied v0.6 Fadilat field, safe DB migration, UI/editor, search, and 15 sourced notes.")
