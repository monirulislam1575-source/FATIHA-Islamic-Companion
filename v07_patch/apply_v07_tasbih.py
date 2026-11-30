from pathlib import Path

p = Path('source/fatiha_android')
assert (p / 'pubspec.yaml').is_file(), 'Flutter source missing'

# SQLite v5: add daily totals without touching existing content or audio records.
f = p / 'lib/data/local_database.dart'
s = f.read_text()
s = s.replace('static const _version = 4;', 'static const _version = 5;', 1)
anchor = "        await db.execute('CREATE INDEX content_favorite_idx ON islamic_content(is_favorite)');\n"
assert anchor in s
s = s.replace(anchor, anchor + "        await db.execute('''CREATE TABLE tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)''');\n", 1)
upgrade = "        if (oldVersion < 4) {\n          await db.execute(\"ALTER TABLE islamic_content ADD COLUMN fadilat_bn TEXT NOT NULL DEFAULT ''\");\n        }\n"
assert upgrade in s
s = s.replace(upgrade, upgrade + "        if (oldVersion < 5) {\n          await db.execute('''CREATE TABLE tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)''');\n        }\n", 1)
f.write_text(s)

counter = r'''import 'package:flutter/material.dart';
import 'package:sqflite/sqflite.dart';
import '../data/local_database.dart';
import '../theme/app_theme.dart';

class TasbihCounterScreen extends StatefulWidget {
  const TasbihCounterScreen({super.key});
  @override
  State<TasbihCounterScreen> createState() => _TasbihCounterScreenState();
}

class _TasbihCounterScreenState extends State<TasbihCounterScreen> {
  int _count = 0;
  bool _loading = true;
  List<Map<String, Object?>> _history = [];
  static const int _target = 100;

  String _dayKey([DateTime? value]) {
    final d = value ?? DateTime.now();
    return '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
  }

  @override
  void initState() { super.initState(); _load(); }

  String? _dbMessage;

  Future<void> _load() async {
    try {
      final db = await LocalDatabase.instance.database;
      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)');
      final rows = await db.query('tasbih_daily', where: 'day_key = ?', whereArgs: [_dayKey()], limit: 1);
      final history = await db.query('tasbih_daily', orderBy: 'day_key DESC', limit: 7);
      if (!mounted) return;
      setState(() {
        _count = rows.isEmpty ? 0 : (rows.first['count'] as int? ?? 0);
        _history = history;
        _loading = false;
        _dbMessage = null;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _dbMessage = 'গণনা সংরক্ষণের ডেটাবেস চালু করা যায়নি। আবার চেষ্টা করুন।';
      });
    }
  }

  Future<void> _save(int next) async {
    final value = next < 0 ? 0 : next;
    try {
      final db = await LocalDatabase.instance.database;
      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)');
      await db.insert('tasbih_daily', {
        'day_key': _dayKey(), 'count': value, 'updated_at': DateTime.now().toIso8601String(),
      }, conflictAlgorithm: ConflictAlgorithm.replace);
      await _load();
    } catch (e) {
      if (!mounted) return;
      setState(() { _dbMessage = 'গণনা সংরক্ষণ হয়নি। আবার চেষ্টা করুন।'; });
    }
  }

  Future<void> _reset() async {
    final ok = await showDialog<bool>(context: context, builder: (context) => AlertDialog(
      title: const Text('আজকের গণনা রিসেট করবেন?'),
      content: const Text('আজকের তাসবিহ গণনা শূন্য হয়ে যাবে।'),
      actions: [TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('না')),
        FilledButton(onPressed: () => Navigator.pop(context, true), child: const Text('রিসেট'))],
    ));
    if (ok == true) await _save(0);
  }

  String _prettyDay(String raw) {
    final parts = raw.split('-');
    if (parts.length != 3) return raw;
    return '${parts[2]}-${parts[1]}-${parts[0]}';
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('ডিজিটাল তাসবিহ'), actions: [
      IconButton(tooltip: 'আজকের গণনা রিসেট', onPressed: _loading ? null : _reset, icon: const Icon(Icons.refresh)),
    ]),
    body: _loading ? const Center(child: CircularProgressIndicator()) : ListView(
      padding: const EdgeInsets.all(20), children: [
        if (_dbMessage != null) Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: Text(_dbMessage!, style: const TextStyle(color: Colors.red), textAlign: TextAlign.center),
        ),
        Card(child: Padding(padding: const EdgeInsets.all(22), child: Column(children: [
          const Text('আজকের যিকির গণনা', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w600, color: FatihaColors.emerald)),
          const SizedBox(height: 18),
          Text('$_count', style: const TextStyle(fontSize: 64, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
          const SizedBox(height: 8),
          ClipRRect(borderRadius: BorderRadius.circular(20), child: LinearProgressIndicator(
            value: (_count / _target).clamp(0.0, 1.0), minHeight: 9,
            backgroundColor: FatihaColors.mist, color: FatihaColors.gold)),
          const SizedBox(height: 8), Text('লক্ষ্য: $_target বার', style: const TextStyle(color: FatihaColors.muted)),
          const SizedBox(height: 22),
          SizedBox(width: 190, height: 190, child: FilledButton(
            style: FilledButton.styleFrom(shape: const CircleBorder(), backgroundColor: FatihaColors.emerald),
            onPressed: () => _save(_count + 1),
            child: const Column(mainAxisAlignment: MainAxisAlignment.center, children: [
              Icon(Icons.touch_app, size: 42), SizedBox(height: 8), Text('গণনা করুন', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            ]),
          )),
          const SizedBox(height: 14),
          Row(mainAxisAlignment: MainAxisAlignment.center, children: [
            OutlinedButton.icon(onPressed: _count == 0 ? null : () => _save(_count - 1), icon: const Icon(Icons.remove), label: const Text('১ কমান')),
            const SizedBox(width: 12),
            OutlinedButton.icon(onPressed: _reset, icon: const Icon(Icons.restart_alt), label: const Text('রিসেট')),
          ]),
        ]))),
        const SizedBox(height: 18),
        const Text('গত ৭ দিনের হিসাব', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
        const SizedBox(height: 8),
        if (_history.isEmpty) const Text('এখনো কোনো গণনা সংরক্ষিত হয়নি।', style: TextStyle(color: FatihaColors.muted)),
        ..._history.map((row) => ListTile(
          contentPadding: EdgeInsets.zero,
          leading: const CircleAvatar(child: Icon(Icons.calendar_today)),
          title: Text(_prettyDay(row['day_key'] as String? ?? '')),
          trailing: Text('${row['count'] ?? 0} বার', style: const TextStyle(fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
        )),
        const SizedBox(height: 12),
        const Text('আপনার গণনা এই ডিভাইসে সংরক্ষিত থাকবে।', textAlign: TextAlign.center, style: TextStyle(fontSize: 12, color: FatihaColors.muted)),
      ],
    ),
  );
}
'''
(p / 'lib/screens/tasbih_counter_screen.dart').write_text(counter)

# Route the existing HOME PAGE fingerprint tile to Tasbih; do not add a shortcut
# inside Dua & Amal. Preserve all existing audio and content behavior.
f = p / 'lib/screens/home_screen.dart'
s = f.read_text()
home_import = "import 'dua_amal_screen.dart';\n"
assert home_import in s, 'Home screen import anchor not found'
s = s.replace(home_import, home_import + "import 'tasbih_counter_screen.dart';\n", 1)
home_tile = "_QuickTile(icon: Icons.fingerprint, title: 'তাসবিহ\\nগণনা', subtitle: 'জিকির গণনা'),"
home_tile_new = "_QuickTile(icon: Icons.fingerprint, title: 'তাসবিহ\\nগণনা', subtitle: 'জিকির গণনা', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const TasbihCounterScreen()))),"
assert home_tile in s, 'Homepage fingerprint tile anchor not found'
s = s.replace(home_tile, home_tile_new, 1)
f.write_text(s)

# Remove the previously misplaced Tasbih shortcut from Dua & Amal.
f = p / 'lib/screens/dua_amal_screen.dart'
s = f.read_text()
s = s.replace("import 'tasbih_counter_screen.dart';\n", "", 1)
misplaced = """    appBar: AppBar(title: Text(widget.favoritesOnly ? 'পছন্দের দোয়া ও আমল' : 'দোয়া ও আমল'),
      actions: [IconButton(tooltip: 'ডিজিটাল তাসবিহ', icon: const Icon(Icons.fingerprint),
        onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const TasbihCounterScreen())))]),"""
original = "    appBar: AppBar(title: Text(widget.favoritesOnly ? 'পছন্দের দোয়া ও আমল' : 'দোয়া ও আমল')),"
assert misplaced in s, 'Misplaced Dua & Amal Tasbih shortcut not found'
s = s.replace(misplaced, original, 1)
f.write_text(s)
print('Applied v0.7 Tasbih and connected the existing homepage fingerprint tile.')


