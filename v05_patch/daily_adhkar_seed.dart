import 'package:sqflite/sqflite.dart';

/// Verified starter adhkar. Entries are inserted only when the same title
/// and source reference are not already present, preserving user content.
Future<void> seedDailyAdhkar(Database db) async {
  final items = <Map<String, String>>[
    {
      'category': 'ঘুমানোর আগের আমল',
      'title_bn': 'ঘুমানোর দোয়া',
      'arabic_text': 'بِاسْمِكَ أَمُوتُ وَأَحْيَا',
      'transliteration_bn': 'বিসমিকা আমূতু ওয়া আহইয়া',
      'meaning_bn': 'আপনার নামেই আমি মরি এবং জীবিত হই।',
      'source_reference': 'সহিহ আল-বুখারি ৬৩১২',
      'authenticity_note': 'সহিহ; হুযাইফা (রা.) থেকে বর্ণিত।',
    },
    {
      'category': 'ঘুম থেকে ওঠার দোয়া',
      'title_bn': 'ঘুম থেকে জাগার দোয়া',
      'arabic_text': 'الْحَمْدُ لِلَّهِ الَّذِي أَحْيَانَا بَعْدَ مَا أَمَاتَنَا وَإِلَيْهِ النُّشُورُ',
      'transliteration_bn': 'আলহামদু লিল্লাহিল্লাযী আহইয়ানা বা‘দা মা আমাতানা ওয়া ইলাইহিন নুশূর',
      'meaning_bn': 'সকল প্রশংসা আল্লাহর, যিনি আমাদের মৃত্যুর পর জীবিত করেছেন; আর তাঁর কাছেই পুনরুত্থান।',
      'source_reference': 'সহিহ আল-বুখারি ৬৩১২',
      'authenticity_note': 'সহিহ; হুযাইফা (রা.) থেকে বর্ণিত।',
    },
    {
      'category': 'সকাল ও সন্ধ্যার যিকির',
      'title_bn': 'সাইয়্যিদুল ইস্তিগফার',
      'arabic_text': 'اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَهَ إِلَّا أَنْتَ خَلَقْتَنِي وَأَنَا عَبْدُكَ وَأَنَا عَلَى عَهْدِكَ وَوَعْدِكَ مَا اسْتَطَعْتُ أَعُوذُ بِكَ مِنْ شَرِّ مَا صَنَعْتُ أَبُوءُ لَكَ بِنِعْمَتِكَ عَلَيَّ وَأَبُوءُ بِذَنْبِي فَاغْفِرْ لِي فَإِنَّهُ لَا يَغْفِرُ الذُّنُوبَ إِلَّا أَنْتَ',
      'transliteration_bn': 'আল্লাহুম্মা আনতা রব্বী, লা ইলাহা ইল্লা আনতা, খালাকতানী ওয়া আনা আবদুকা, ওয়া আনা ‘আলা আহদিকা ওয়া ওয়া‘দিকা মাসতাতা‘তু, আ‘ঊযু বিকা মিন শাররি মা সানা‘তু, আবূউ লাকা বিনি‘মাতিকা ‘আলাইয়্যা, ওয়া আবূউ বিযাম্বী, ফাগফির লী, ফা ইন্নাহু লা ইয়াগফিরুয-যুনূবা ইল্লা আনতা।',
      'meaning_bn': 'হে আল্লাহ! আপনি আমার রব; আপনি ছাড়া কোনো উপাস্য নেই। আপনি আমাকে সৃষ্টি করেছেন এবং আমি আপনার বান্দা। আমি যথাসাধ্য আপনার অঙ্গীকারে অটল আছি। আমি আমার কৃতকর্মের অনিষ্ট থেকে আপনার আশ্রয় চাই। আপনার অনুগ্রহ স্বীকার করছি এবং নিজের পাপও স্বীকার করছি। তাই আমাকে ক্ষমা করুন; আপনি ছাড়া পাপ ক্ষমা করার কেউ নেই।',
      'source_reference': 'সহিহ আল-বুখারি ৬৩০৬',
      'authenticity_note': 'সহিহ; শাদ্দাদ ইবন আওস (রা.) থেকে বর্ণিত। হাদিসে সকাল ও রাতে দৃঢ় বিশ্বাসসহ পাঠের ফজিলত এসেছে।',
    },
  ];

  for (final item in items) {
    final existing = await db.query(
      'islamic_content',
      columns: ['id'],
      where: 'title_bn = ? AND source_reference = ?',
      whereArgs: [item['title_bn'], item['source_reference']],
      limit: 1,
    );
    if (existing.isEmpty) {
      await db.insert('islamic_content', {
        ...item,
        'is_favorite': 0,
        'audio_url': '',
        'audio_local_path': '',
        'audio_license_note': '',
      });
    }
  }
}
