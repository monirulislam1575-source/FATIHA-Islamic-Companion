from pathlib import Path

p = Path("source/fatiha_android/lib/screens/dua_amal_screen.dart")
s = p.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit(f"Expected source block not found: {label}")
    s = s.replace(old, new, 1)

replace_once(
"""    appBar: AppBar(title: Text(widget.favoritesOnly ? 'পছন্দের দোয়া ও আমল' : 'দোয়া ও আমল')),""",
"""    appBar: AppBar(
      title: Text(widget.favoritesOnly ? 'পছন্দের দোয়া ও আমল' : 'দোয়া ও আমল'),
      actions: [
        if (!widget.favoritesOnly)
          IconButton(
            tooltip: 'নতুন কন্টেন্ট যোগ করুন',
            onPressed: () => _edit(),
            icon: const Icon(Icons.add_circle_outline),
          ),
      ],
    ),""",
"visible app-bar add action")

replace_once(
"""    const SizedBox(height: 8), const Text('যাচাই করা আরবি, বাংলা উচ্চারণ, অর্থ ও সূত্র যুক্ত হলে এখানে অফলাইনে পড়তে পারবেন।', textAlign: TextAlign.center,
      style: TextStyle(color: FatihaColors.muted)),
  ])));""",
"""    const SizedBox(height: 8), const Text('যাচাই করা আরবি, বাংলা উচ্চারণ, অর্থ ও সূত্র যুক্ত হলে এখানে অফলাইনে পড়তে পারবেন।', textAlign: TextAlign.center,
      style: TextStyle(color: FatihaColors.muted)),
    if (!widget.favoritesOnly) ...[
      const SizedBox(height: 18),
      FilledButton.icon(
        onPressed: () => _edit(),
        icon: const Icon(Icons.add),
        label: const Text('প্রথম কন্টেন্ট যোগ করুন'),
      ),
    ],
  ])));""",
"empty state add action")

replace_once(
"""  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.item == null ? 'নতুন দোয়া/আমল' : 'কন্টেন্ট সম্পাদনা'),
    content: SizedBox(width: 440, child: Form(key: _form, child: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
      _field('category', 'বিভাগ', required: true), _field('title', 'শিরোনাম', required: true),
      _field('arabic', 'আরবি', lines: 2), _field('translit', 'বাংলা উচ্চারণ', lines: 2),
      _field('meaning', 'বাংলা অর্থ', lines: 3), _field('fadilat', 'ফযিলত (নির্ভরযোগ্য সূত্রসহ)', lines: 3),
      _field('source', 'সূত্র/রেফারেন্স'),
      _field('auth', 'যাচাই/বিশুদ্ধতা নোট', lines: 2),
      const Divider(), const Align(alignment: Alignment.centerLeft, child: Text('অডিও সেটিংস', style: TextStyle(fontWeight: FontWeight.bold))),
      _field('url', 'অডিও URL (ঐচ্ছিক)'), _field('path', 'ডিভাইসের অডিও ফাইল পাথ (ঐচ্ছিক)'),
      _field('license', 'অডিও ব্যবহারের অনুমতি/লাইসেন্স নোট'),
      const Text('ধর্মীয় লেখা প্রকাশের আগে নির্ভরযোগ্য উৎস দিয়ে যাচাই করুন।', style: TextStyle(fontSize: 12)),
    ])))),
    actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('বাতিল')),
      FilledButton(onPressed: () {
        if (!_form.currentState!.validate()) return;
        String v(String k) => _c[k]!.text.trim();
        final old = widget.item;
        Navigator.pop(context, IslamicContent(id: old?.id, category: v('category'), titleBn: v('title'),
          arabicText: v('arabic'), transliterationBn: v('translit'), meaningBn: v('meaning'), fadilatBn: v('fadilat'),
          sourceReference: v('source'), authenticityNote: v('auth'), isFavorite: old?.isFavorite ?? false,
          audioUrl: v('url'), audioLocalPath: v('path'), audioLicenseNote: v('license')));
      }, child: const Text('সংরক্ষণ'))],
  );""",
"""  @override
  Widget build(BuildContext context) => AlertDialog(
    scrollable: true,
    insetPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 20),
    title: Text(widget.item == null ? 'নতুন দোয়া/আমল' : 'কন্টেন্ট সম্পাদনা'),
    content: SizedBox(width: 440, child: Form(key: _form, child: Column(mainAxisSize: MainAxisSize.min, children: [
      _field('category', 'বিভাগ', required: true), _field('title', 'শিরোনাম', required: true),
      _field('arabic', 'আরবি', lines: 2), _field('translit', 'বাংলা উচ্চারণ', lines: 2),
      _field('meaning', 'বাংলা অর্থ', lines: 3), _field('fadilat', 'ফযিলত (নির্ভরযোগ্য সূত্রসহ)', lines: 3),
      _field('source', 'সূত্র/রেফারেন্স'),
      _field('auth', 'যাচাই/বিশুদ্ধতা নোট', lines: 2),
      const Divider(), const Align(alignment: Alignment.centerLeft, child: Text('অডিও সেটিংস', style: TextStyle(fontWeight: FontWeight.bold))),
      _field('url', 'অডিও URL (ঐচ্ছিক)'), _field('path', 'ডিভাইসের অডিও ফাইল পাথ (ঐচ্ছিক)'),
      _field('license', 'অডিও ব্যবহারের অনুমতি/লাইসেন্স নোট'),
      const Text('ধর্মীয় লেখা প্রকাশের আগে নির্ভরযোগ্য উৎস দিয়ে যাচাই করুন।', style: TextStyle(fontSize: 12)),
    ]))),
    actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('বাতিল')),
      FilledButton(onPressed: () {
        if (!_form.currentState!.validate()) return;
        String v(String k) => _c[k]!.text.trim();
        final old = widget.item;
        Navigator.pop(context, IslamicContent(id: old?.id, category: v('category'), titleBn: v('title'),
          arabicText: v('arabic'), transliterationBn: v('translit'), meaningBn: v('meaning'), fadilatBn: v('fadilat'),
          sourceReference: v('source'), authenticityNote: v('auth'), isFavorite: old?.isFavorite ?? false,
          audioUrl: v('url'), audioLocalPath: v('path'), audioLicenseNote: v('license')));
      }, child: const Text('সংরক্ষণ'))],
  );""",
"mobile-friendly scrollable editor")

p.write_text(s, encoding="utf-8")
print("Mobile content-add UI patch applied.")
# CI trigger after workflow YAML formatting correction.
