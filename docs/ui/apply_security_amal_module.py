from pathlib import Path

root = Path('source/fatiha_android') if Path('source/fatiha_android').exists() else Path('source')
home = root / 'lib/screens/home_screen.dart'
dua = root / 'lib/screens/dua_amal_screen.dart'

h = home.read_text(encoding='utf-8')
old_tile = "_QuickTile(icon: Icons.headphones_rounded, title: 'অডিও', subtitle: 'কুরআন তিলাওয়াত', onTap: () => _go(context, const QuranReaderScreen())),"
new_tile = "_QuickTile(icon: Icons.shield_moon_rounded, title: 'সুরক্ষা ও বিশেষ আমল', subtitle: 'দোয়া ও আমল', onTap: () => _go(context, const DuaAmalScreen(initialCategory: 'সুরক্ষা ও বিশেষ আমল'))),"
if old_tile not in h:
    if new_tile not in h:
        raise SystemExit('Could not locate the home audio quick tile for a safe replacement')
else:
    h = h.replace(old_tile, new_tile, 1)
home.write_text(h, encoding='utf-8')

s = dua.read_text(encoding='utf-8')
replacements = [
("""  const DuaAmalScreen({super.key, this.favoritesOnly = false});
  final bool favoritesOnly;""",
 """  const DuaAmalScreen({super.key, this.favoritesOnly = false, this.initialCategory});
  final bool favoritesOnly;
  final String? initialCategory;"""),
("""  @override
  void initState() {
    super.initState();
    _itemsFuture = _load();""",
 """  @override
  void initState() {
    super.initState();
    _category = widget.initialCategory;
    _itemsFuture = _load();"""),
("""    ('দৈনন্দিন অন্যান্য সুন্নাহ ও আমল', 'দৈনন্দিন অন্যান্য সুন্নাহ ও আমল'),
  ];""",
 """    ('দৈনন্দিন অন্যান্য সুন্নাহ ও আমল', 'দৈনন্দিন অন্যান্য সুন্নাহ ও আমল'),
    ('সুরক্ষা ও বিশেষ আমল', 'সুরক্ষা ও বিশেষ আমল'),
  ];"""),
("""      builder: (_) => _ContentEditor(item: item),""",
 """      builder: (_) => _ContentEditor(item: item, initialCategory: widget.initialCategory),"""),
("""      title: Text(widget.favoritesOnly ? 'পছন্দের দোয়া ও আমল' : 'দোয়া ও আমল'),""",
 """      title: Text(widget.favoritesOnly ? 'পছন্দের দোয়া ও আমল' : (widget.initialCategory ?? 'দোয়া ও আমল')),"""),
("""  const _ContentEditor({this.item});
  final IslamicContent? item;""",
 """  const _ContentEditor({this.item, this.initialCategory});
  final IslamicContent? item;
  final String? initialCategory;"""),
("""      'category': TextEditingController(text: x?.category ?? 'সকাল'),""",
 """      'category': TextEditingController(text: x?.category ?? widget.initialCategory ?? 'সকাল'),"""),
]
for old, new in replacements:
    if old not in s:
        if new not in s:
            raise SystemExit('Could not safely locate expected Dua/Amal source block: ' + old[:70].replace('\n', ' '))
    else:
        s = s.replace(old, new, 1)

if 'initialCategory' not in s or "('সুরক্ষা ও বিশেষ আমল', 'সুরক্ষা ও বিশেষ আমল')" not in s:
    raise SystemExit('Security category integration incomplete')
dua.write_text(s, encoding='utf-8')

# Add a small, source-traceable protection collection to the existing seed.
# The database seed checks titles before inserting, so user edits/favorites remain intact.
seed = root / 'lib/data/daily_adhkar_seed.dart'
seed_text = seed.read_text(encoding='utf-8')
seed_marker = "  for (final item in items) {"
if seed_marker not in seed_text:
    raise SystemExit('Could not locate the existing daily adhkar seed insertion point')

protection_items = r"""
  final protectionItems = <Map<String, String>>[
    {
      'category': 'সুরক্ষা ও বিশেষ আমল',
      'title_bn': 'সকাল-সন্ধ্যার সুরক্ষার দোয়া',
      'fadilat_bn': 'হাদিসে সকালে ও সন্ধ্যায় তিনবার পাঠের কথা এসেছে। বর্ণনায় সকাল থেকে সন্ধ্যা বা সন্ধ্যা থেকে সকাল পর্যন্ত আকস্মিক বিপদ থেকে সুরক্ষার সুসংবাদ রয়েছে; এটিকে আল্লাহর ওপর ভরসা ও দোয়া হিসেবে পড়ুন। (সুনান আবু দাউদ ৫০৮৮)',
      'arabic_text': 'بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ',
      'transliteration_bn': 'বিসমিল্লাহিল্লাযী লা ইয়াদুররু মা‘আসমিহী শাইউন ফিল আরদি ওয়ালা ফিস সামা-ই, ওয়া হুয়াস সামীউল আলীম।',
      'meaning_bn': 'আল্লাহর নামে, যাঁর নামের সঙ্গে আসমান ও জমিনের কোনো কিছুই ক্ষতি করতে পারে না। তিনি সর্বশ্রোতা, সর্বজ্ঞ।',
      'source_reference': 'সুনান আবু দাউদ ৫০৮৮; জামে আত-তিরমিযি ৩৩৮৮',
      'authenticity_note': 'সহিহ (আল-আলবানী)। সকালে ৩ বার ও সন্ধ্যায় ৩ বার।',
    },
    {
      'category': 'সুরক্ষা ও বিশেষ আমল',
      'title_bn': 'তিন কুল—সকাল-সন্ধ্যার আমল',
      'fadilat_bn': 'সূরা ইখলাস, সূরা ফালাক ও সূরা নাস সকাল ও সন্ধ্যায় প্রতিটি তিনবার পাঠ করতে বলা হয়েছে; হাদিসে এগুলোকে সবকিছুর বিপরীতে যথেষ্ট হওয়ার কথা এসেছে। (সুনান আবু দাউদ ৫০৮২; জামে আত-তিরমিযি ৩৫৭৫)',
      'arabic_text': 'سُورَةُ الْإِخْلَاصِ:\nقُلْ هُوَ اللَّهُ أَحَدٌ ۝ اللَّهُ الصَّمَدُ ۝ لَمْ يَلِدْ وَلَمْ يُولَدْ ۝ وَلَمْ يَكُنْ لَهُ كُفُوًا أَحَدٌ\n\nسُورَةُ الْفَلَقِ:\nقُلْ أَعُوذُ بِرَبِّ الْفَلَقِ ۝ مِنْ شَرِّ مَا خَلَقَ ۝ وَمِنْ شَرِّ غَاسِقٍ إِذَا وَقَبَ ۝ وَمِنْ شَرِّ النَّفَّاثَاتِ فِي الْعُقَدِ ۝ وَمِنْ شَرِّ حَاسِدٍ إِذَا حَسَدَ\n\nسُورَةُ النَّاسِ:\nقُلْ أَعُوذُ بِرَبِّ النَّاسِ ۝ مَلِكِ النَّاسِ ۝ إِلَٰهِ النَّاسِ ۝ مِنْ شَرِّ الْوَسْوَاسِ الْخَنَّاسِ ۝ الَّذِي يُوَسْوِسُ فِي صُدُورِ النَّاسِ ۝ مِنَ الْجِنَّةِ وَالنَّاسِ',
      'transliteration_bn': 'সূরা ইখলাস, সূরা ফালাক ও সূরা নাস—প্রতিটি পূর্ণ সূরা সকাল ৩ বার এবং সন্ধ্যায় ৩ বার পড়ুন।',
      'meaning_bn': 'সূরা ইখলাসে আল্লাহর একত্ব ও অমুখাপেক্ষিতা; সূরা ফালাকে সৃষ্টির অনিষ্ট, রাতের অন্ধকার, গিরায় ফুঁকদানকারিণী ও হিংসুকের অনিষ্ট থেকে আশ্রয়; সূরা নাসে কুমন্ত্রণা দানকারী জিন ও মানুষের অনিষ্ট থেকে আশ্রয় চাওয়া হয়েছে।',
      'source_reference': 'সুনান আবু দাউদ ৫০৮২; জামে আত-তিরমিযি ৩৫৭৫; সূরা ১১২–১১৪',
      'authenticity_note': 'সুনান আবু দাউদ ৫০৮২—হাসান (আল-আলবানী)। প্রতিটি সূরা তিনবার করে সকাল ও সন্ধ্যায়।',
    },
    {
      'category': 'সুরক্ষা ও বিশেষ আমল',
      'title_bn': 'শিশুদের সুরক্ষার দোয়া',
      'fadilat_bn': 'রাসূলুল্লাহ ﷺ হাসান ও হুসাইন (রা.)-এর জন্য এই দোয়া পড়ে আল্লাহর আশ্রয় চাইতেন। (সহিহ আল-বুখারি ৩৩৭১)',
      'arabic_text': 'أَعُوذُ بِكَلِمَاتِ اللَّهِ التَّامَّةِ مِنْ كُلِّ شَيْطَانٍ وَهَامَّةٍ وَمِنْ كُلِّ عَيْنٍ لَامَّةٍ',
      'transliteration_bn': 'আ‘ঊযু বিকালিমাতিল্লাহিত তাম্মাতি মিন কুল্লি শাইত্বানিন ওয়া হাম্মাতিন, ওয়া মিন কুল্লি ‘আইনিল লাম্মাহ।',
      'meaning_bn': 'আমি আল্লাহর পরিপূর্ণ বাণীসমূহের আশ্রয় চাই—প্রত্যেক শয়তান, ক্ষতিকর প্রাণী এবং প্রত্যেক ক্ষতিকর নজর থেকে।',
      'source_reference': 'সহিহ আল-বুখারি ৩৩৭১; সুনান আবু দাউদ ৪৭৩৭',
      'authenticity_note': 'সহিহ। নবী ﷺ শিশু হাসান ও হুসাইন (রা.)-এর জন্য এ দোয়া পড়তেন। হাদিসে নির্দিষ্ট পাঠসংখ্যা নির্ধারিত নেই।',
    },
    {
      'category': 'সুরক্ষা ও বিশেষ আমল',
      'title_bn': 'কোনো স্থানে অবস্থানকালে সুরক্ষার দোয়া',
      'fadilat_bn': 'কোনো স্থানে অবস্থান করে এই দোয়া পড়লে সেখান থেকে চলে যাওয়া পর্যন্ত ক্ষতি থেকে সুরক্ষার সুসংবাদ সহিহ মুসলিমে এসেছে। (সহিহ মুসলিম ২৭০৮)',
      'arabic_text': 'أَعُوذُ بِكَلِمَاتِ اللَّهِ التَّامَّاتِ مِنْ شَرِّ مَا خَلَقَ',
      'transliteration_bn': 'আ‘ঊযু বিকালিমাতিল্লাহিত তাম্মাতি মিন শাররি মা খালাক।',
      'meaning_bn': 'আমি আল্লাহর পরিপূর্ণ বাণীসমূহের আশ্রয় চাই, তিনি যা সৃষ্টি করেছেন তার অনিষ্ট থেকে।',
      'source_reference': 'সহিহ মুসলিম ২৭০৮',
      'authenticity_note': 'সহিহ। সফরে বা অন্য কোনো স্থানে অবস্থান করলে একবার পড়ুন; হাদিসে নির্দিষ্ট সংখ্যার উল্লেখ নেই।',
    },
    {
      'category': 'সুরক্ষা ও বিশেষ আমল',
      'title_bn': 'ঋণ ও হালাল রিজিকের দোয়া',
      'fadilat_bn': 'আলী (রা.)-কে রাসূলুল্লাহ ﷺ এই দোয়া শিখিয়েছিলেন। বর্ণনায় পাহাড়সম ঋণের কথাও এসেছে; হাদিসটি হাসান হিসেবে বর্ণিত। (জামে আত-তিরমিযি ৩৫৬৩)',
      'arabic_text': 'اللَّهُمَّ اكْفِنِي بِحَلَالِكَ عَنْ حَرَامِكَ، وَأَغْنِنِي بِفَضْلِكَ عَمَّنْ سِوَاكَ',
      'transliteration_bn': 'আল্লাহুম্মাকফিনী বিহালালিকা ‘আন হারামিকা, ওয়া আগনিনী বিফাদলিকা ‘আম্মান সিওয়াক।',
      'meaning_bn': 'হে আল্লাহ, আপনার হালাল দ্বারা আমাকে হারাম থেকে বাঁচিয়ে যথেষ্ট করুন এবং আপনার অনুগ্রহে আপনি ছাড়া অন্য সবার মুখাপেক্ষিতা থেকে মুক্ত করুন।',
      'source_reference': 'জামে আত-তিরমিযি ৩৫৬৩',
      'authenticity_note': 'হাসান গরীব (ইমাম তিরমিযি); হাসান হিসেবে তাহকিকেও উল্লেখিত। হাদিসে নির্দিষ্ট পাঠসংখ্যা বলা হয়নি।',
    },
  ];
  final existingProtectionTitles = items.map((item) => item['title_bn']).toSet();
  items.addAll(protectionItems.where(
    (item) => !existingProtectionTitles.contains(item['title_bn']),
  ));
"""
if 'final protectionItems = <Map<String, String>>[' not in seed_text:
    seed_text = seed_text.replace(seed_marker, protection_items + seed_marker, 1)
    seed.write_text(seed_text, encoding='utf-8')
else:
    print('Protection seed already exists; leaving it unchanged.')

print('Security & Special Amal now opens the existing SQLite-backed Dua/Amal manager filtered to its category. Four source-traceable protection entries are added idempotently; existing content and favorites are preserved.')
