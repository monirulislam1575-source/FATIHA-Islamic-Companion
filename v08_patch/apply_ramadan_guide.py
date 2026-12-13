from pathlib import Path

root = Path("source/fatiha_android")
feature = root / "lib/features/ramadan/presentation"
feature.mkdir(parents=True, exist_ok=True)

guide = feature / "ramadan_guide_screen.dart"
guide.write_text(r"""
import 'package:flutter/material.dart';

class RamadanGuideScreen extends StatelessWidget {
  const RamadanGuideScreen({super.key});

  static const _sections = <_GuideSection>[
    _GuideSection('রোজার পরিচয় ও উদ্দেশ্য', Icons.menu_book_outlined, [
      'রমজানের রোজা ইসলামের ফরজ ইবাদত। এর উদ্দেশ্য তাকওয়া অর্জন। (আল-কুরআন, সূরা আল-বাকারা ২:১৮৩–১৮৫)',
      'রোজা সুবহে সাদিক থেকে সূর্যাস্ত পর্যন্ত নিয়তসহ পানাহার ও রোজা ভঙ্গকারী কাজ থেকে বিরত থাকার ইবাদত।',
      'চাঁদ দেখা ও মাস গণনার বিষয়ে স্থানীয় নির্ভরযোগ্য কর্তৃপক্ষের ঘোষণার অনুসরণ করতে হবে। (সহিহ বুখারি ১৯০৯; সহিহ মুসলিম ১০৮১)',
    ], 'সূত্র: আল-কুরআন ২:১৮৩–১৮৫; সহিহ বুখারি ১৯০৯।'),
    _GuideSection('সেহরি ও রোজার নিয়ত', Icons.nightlight_outlined, [
      'সেহরি খাওয়া সুন্নত ও বরকতময়; তবে সেহরি না খেলেও রোজা সহিহ হতে পারে। (সহিহ বুখারি ১৯২৩; সহিহ মুসলিম ১০৯৫)',
      'রোজার নিয়ত মূলত অন্তরের সংকল্প। মুখে নির্দিষ্ট আরবি বাক্য পড়াকে নবী ﷺ থেকে প্রমাণিত বাধ্যতামূলক দোয়া বলা যাবে না।',
      'রমজানের প্রতিদিনের নিয়ত ও সময়সংক্রান্ত বিস্তারিত বিধান মাজহাবভেদে ব্যাখ্যাত; অ্যাপে হানাফি ফিকহের যাচাইকৃত নির্দেশনা আলাদা করে দেখানো হবে।',
    ], 'সূত্র: সহিহ বুখারি ১৯২৩; সহিহ মুসলিম ১০৯৫।'),
    _GuideSection('ইফতারের দোয়া ও আদব', Icons.wb_sunny_outlined, [
      'সূর্যাস্ত নিশ্চিত হলে অযথা দেরি না করে ইফতার করা সুন্নত। (সহিহ বুখারি ১৯৫৭; সহিহ মুসলিম ১০৯৮)',
      'ইফতারের সময়ের একটি বর্ণিত দোয়া: ذَهَبَ الظَّمَأُ وَابْتَلَّتِ الْعُرُوقُ وَثَبَتَ الْأَجْرُ إِنْ شَاءَ اللَّهُ',
      'উচ্চারণ: যাহাবায্-যমাউ, ওয়াবতাল্লাতিল উরূকু, ওয়া সাবাতাল আজরু ইনশাআল্লাহ। অর্থ: পিপাসা দূর হলো, শিরা-উপশিরা সিক্ত হলো এবং আল্লাহ চাইলে প্রতিদান নিশ্চিত হলো।',
      'ইফতারের সময় নিজের প্রয়োজনীয় দোয়া করাও উত্তম; দোয়া কবুলের বিষয়ে রোজাদারের ফজিলত বর্ণিত হয়েছে।',
    ], 'সূত্র: সুনান আবু দাউদ ২৩৫৭; সহিহ বুখারি ১৯৫৭।'),
    _GuideSection('রোজা ভঙ্গের বিষয়', Icons.info_outline, [
      'ইচ্ছাকৃতভাবে খাওয়া-পান করা এবং রমজানের দিনের বেলায় স্বামী-স্ত্রীর সহবাস রোজা ভঙ্গের গুরুতর কারণ।',
      'ইচ্ছাকৃত বমি, অনিচ্ছাকৃত বমি, ভুলে খাওয়া, ওষুধ, ইনজেকশন, ইনহেলার, রক্ত পরীক্ষা ইত্যাদির বিধান এক নয়; কিছু বিষয়ে ফিকহি মতভেদ আছে।',
      'কোনো ঘটনা ঘটলে নিজে নিজে কাফফারা নির্ধারণ না করে ঘটনার বিস্তারিত জানিয়ে যোগ্য আলেম/মুফতির কাছে মাসআলা জেনে নিতে হবে।',
      'রোজা ভঙ্গ হয়েছে কি না এবং কাজা বা কাফফারা লাগবে কি না—তা কারণ, ইচ্ছা, পরিস্থিতি ও অনুসৃত ফিকহি মতের ওপর নির্ভর করে।',
    ], 'নোট: জটিল ও ব্যক্তিগত মাসআলায় যোগ্য মুফতির পরামর্শ নিন।'),
    _GuideSection('কারা রোজা না রাখার ছাড় পেতে পারেন', Icons.health_and_safety_outlined, [
      'অসুস্থতা বা সফরের কারণে রোজা রাখা কষ্টকর/ক্ষতিকর হলে কুরআনে ছাড়ের বিধান আছে; পরে সমসংখ্যক দিন কাজা করার নির্দেশ রয়েছে। (আল-বাকারা ২:১৮৪–১৮৫)',
      'গর্ভবতী বা স্তন্যদানকারী নারী, দীর্ঘমেয়াদি অসুস্থ ব্যক্তি, অতি বৃদ্ধ এবং ঋতুস্রাব/নিফাসের বিষয়ে পৃথক ফিকহি বিধান রয়েছে।',
      'কাজা, ফিদিয়া বা অন্য করণীয় ব্যক্তির অবস্থা ও ফিকহি মত অনুযায়ী নির্ধারিত হয়; সবার জন্য একই নিয়ম নয়।',
    ], 'সূত্র: আল-কুরআন ২:১৮৪–১৮৫। ব্যক্তিগত সিদ্ধান্তে আলেমের পরামর্শ নিন।'),
    _GuideSection('কাজা, ফিদিয়া ও কাফফারা', Icons.fact_check_outlined, [
      'কাজা হলো ছুটে যাওয়া রোজার পরিবর্তে পরে রোজা রাখা।',
      'ফিদিয়া নির্দিষ্ট অক্ষমতার ক্ষেত্রে প্রযোজ্য হতে পারে; এর পরিমাণ ও প্রয়োগ স্থানীয় নির্ভরযোগ্য ফতোয়া অনুযায়ী যাচাই করতে হবে।',
      'কাফফারা সব রোজা ভঙ্গের ক্ষেত্রে এক নিয়মে প্রযোজ্য নয়। ইচ্ছাকৃত সহবাসসহ নির্দিষ্ট ঘটনার জন্য বিস্তারিত বিধান আছে।',
      'অ্যাপে যাচাইকৃত হানাফি ফিকহের সূত্র ছাড়া কোনো নির্দিষ্ট অর্থমূল্য বা কাফফারার সংখ্যা দেখানো হবে না।',
    ], 'নোট: নির্দিষ্ট ঘটনার মাসআলা আলাদা করে যাচাইযোগ্য।'),
    _GuideSection('রোজার সুন্নত ও আদব', Icons.favorite_border, [
      'সেহরি খাওয়া এবং ইফতার যথাসময়ে করা। (বুখারি ১৯২৩, ১৯৫৭)',
      'মিথ্যা, গিবত, অশ্লীল কথা ও ঝগড়া থেকে বিরত থাকা; রোজার আত্মিক উদ্দেশ্য রক্ষা করা।',
      'কুরআন তিলাওয়াত, দান-সদকা, দোয়া, ইস্তিগফার ও আত্মশুদ্ধিতে সময় দেওয়া।',
      'ইবাদতের পাশাপাশি পরিবার, প্রতিবেশী ও অসহায় মানুষের হক আদায় করা।',
    ], 'সূত্র: সহিহ বুখারি ১৯০৩, ১৯২৩, ১৯৫৭।'),
    _GuideSection('তারাবি, শেষ দশক ও ইতিকাফ', Icons.account_balance_outlined, [
      'রমজানের রাতে ঈমান ও সওয়াবের আশায় কিয়াম/তারাবি আদায়ের ফজিলত সহিহ হাদিসে বর্ণিত। (সহিহ বুখারি ২০০৯; সহিহ মুসলিম ৭৫৯)',
      'শেষ দশকে লাইলাতুল কদর অনুসন্ধান করতে উৎসাহ দেওয়া হয়েছে। (সহিহ বুখারি ২০২০)',
      'ইতিকাফের বিস্তারিত শর্ত, স্থান, সময় ও নারীদের বিধান ফিকহি সূত্র অনুযায়ী আলাদা করে দেখানো হবে।',
    ], 'সূত্র: সহিহ বুখারি ২০০৯, ২০২০; সহিহ মুসলিম ৭৫৯।'),
    _GuideSection('লাইলাতুল কদরের দোয়া', Icons.stars_outlined, [
      'আয়িশা (রা.) জিজ্ঞেস করলে রাসুল ﷺ লাইলাতুল কদরে পড়ার দোয়া শিখিয়েছেন:',
      'اللَّهُمَّ إِنَّكَ عَفُوٌّ تُحِبُّ الْعَفْوَ فَاعْفُ عَنِّي',
      'উচ্চারণ: আল্লাহুম্মা ইন্নাকা আফুউউন, তুহিব্বুল আফওয়া, ফা’ফু আন্নি।',
      'অর্থ: হে আল্লাহ, নিশ্চয়ই আপনি ক্ষমাশীল, ক্ষমা করতে ভালোবাসেন; অতএব আমাকে ক্ষমা করুন।',
    ], 'সূত্র: জামে আত-তিরমিজি ৩৫১৩; হাদিসটি হাসান সহিহ হিসেবে বর্ণিত।'),
    _GuideSection('যাকাত, সদকা ও দান', Icons.volunteer_activism_outlined, [
      'রমজানে দান-সদকা ও মানুষের উপকারে বিশেষ যত্নবান হওয়া উত্তম; তবে যাকাতের হিসাব ও শর্ত আলাদা বিধান।',
      'যাকাতের নিসাব, সম্পদের ধরন, বছর পূর্ণ হওয়া এবং প্রাপকের যোগ্যতা যাচাই করে হিসাব করতে হবে।',
      'ফিতরা/সাদাকাতুল ফিতরের পরিমাণ ও সময় স্থানীয় কর্তৃপক্ষের নির্ভরযোগ্য ঘোষণা অনুযায়ী অনুসরণ করতে হবে।',
    ], 'নোট: যাকাত ও ফিতরার হিসাব যাচাইকৃত স্থানীয় নির্দেশনা দিয়ে আলাদা ক্যালকুলেটরে যুক্ত করা হবে।'),
    _GuideSection('রমজানের হাদিস ও ফজিলত', Icons.library_books_outlined, [
      'যে ব্যক্তি ঈমান ও সওয়াবের আশায় রমজানের রোজা রাখে, তার পূর্বের গুনাহ ক্ষমার সুসংবাদ এসেছে। (সহিহ বুখারি ১৯০১; সহিহ মুসলিম ৭৬০)',
      'সেহরিতে বরকত রয়েছে। (সহিহ বুখারি ১৯২৩)',
      'ইফতার দ্রুত করার মধ্যে কল্যাণ রয়েছে। (সহিহ বুখারি ১৯৫৭)',
      'রমজানের শেষ দশকে নবী ﷺ ইবাদতে অধিক পরিশ্রম করতেন। (সহিহ বুখারি ২০২৪; সহিহ মুসলিম ১১৭৪)',
    ], 'প্রতিটি হাদিসের নম্বর প্রকাশিত সংস্করণভেদে ভিন্ন হতে পারে; আন্তর্জাতিক নম্বরও দেখানো হবে।'),
  ];

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(title: const Text('রমজান গাইড')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(20),
              gradient: LinearGradient(
                colors: [colors.primary, colors.primaryContainer],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
            ),
            child: const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('رمضان كريم', style: TextStyle(color: Colors.white, fontSize: 27, fontWeight: FontWeight.bold)),
                SizedBox(height: 8),
                Text('রমজানের নিয়ম, মাসআলা, দোয়া, হাদিস ও আমল', style: TextStyle(color: Colors.white, fontSize: 16)),
                SizedBox(height: 6),
                Text('প্রতিটি বিষয়ে সূত্র উল্লেখ করা হয়েছে। জটিল ব্যক্তিগত মাসআলায় যোগ্য আলেমের পরামর্শ নিন।', style: TextStyle(color: Colors.white70, height: 1.4)),
              ],
            ),
          ),
          const SizedBox(height: 14),
          ..._sections.map((section) => Card(
            margin: const EdgeInsets.only(bottom: 10),
            clipBehavior: Clip.antiAlias,
            child: ExpansionTile(
              leading: Icon(section.icon, color: colors.primary),
              title: Text(section.title, style: const TextStyle(fontWeight: FontWeight.w600)),
              childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
              children: [
                ...section.points.map((point) => Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Icon(Icons.circle, size: 7, color: colors.primary),
                      const SizedBox(width: 10),
                      Expanded(child: Text(point, style: const TextStyle(height: 1.55))),
                    ],
                  ),
                )),
                Align(
                  alignment: Alignment.centerLeft,
                  child: Text(section.source, style: TextStyle(fontSize: 12, color: colors.primary, fontWeight: FontWeight.w600)),
                ),
              ],
            ),
          )),
          const SizedBox(height: 8),
          const Text(
            'ধর্মীয় তথ্য সতর্কতার সঙ্গে সংকলিত। এটি ব্যক্তিগত ফতোয়া নয়। স্থানীয়ভাবে প্রচলিত হানাফি ফিকহের বিস্তারিত বিধান যাচাই করে পরবর্তী সংস্করণে সম্প্রসারণ করা হবে।',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 12, height: 1.5),
          ),
        ],
      ),
    );
  }
}

class _GuideSection {
  const _GuideSection(this.title, this.icon, this.points, this.source);
  final String title;
  final IconData icon;
  final List<String> points;
  final String source;
}
""".lstrip(), encoding="utf-8")

home = feature / "ramadan_home_screen.dart"
s = home.read_text(encoding="utf-8")
if "ramadan_guide_screen.dart" not in s:
    s = s.replace(
        "import 'package:flutter/material.dart';",
        "import 'package:flutter/material.dart';\nimport 'ramadan_guide_screen.dart';",
        1,
    )
anchor = "          const SizedBox(height: 18),\n          Text('আপনার জেলা নির্বাচন করুন'"
button = """          const SizedBox(height: 12),
          OutlinedButton.icon(
            icon: const Icon(Icons.menu_book_outlined),
            label: const Text('রমজান গাইড — নিয়ম, দোয়া, হাদিস ও আমল'),
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute(builder: (_) => const RamadanGuideScreen()),
            ),
          ),
          const SizedBox(height: 18),
          Text('আপনার জেলা নির্বাচন করুন'"""
if "RamadanGuideScreen()" not in s:
    if anchor not in s:
        raise SystemExit("Ramadan home insertion anchor missing; refusing unsafe patch.")
    s = s.replace(anchor, button, 1)
home.write_text(s, encoding="utf-8")
print("Added Ramadan Guide screen and navigation tile.")
