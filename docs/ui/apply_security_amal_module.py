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
print('Security & Special Amal now opens the existing SQLite-backed Dua/Amal manager filtered to its category. Add/Edit/Delete/Search/Favorites and source/authenticity fields are reused; no database migration required.')
