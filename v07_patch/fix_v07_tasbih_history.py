from pathlib import Path

p = Path('source/fatiha_android/lib/screens/tasbih_counter_screen.dart')
s = p.read_text()

# Add native Android haptic feedback to Tasbih tap controls.
service_import = "import 'package:flutter/material.dart';\\n"
assert service_import in s, 'Flutter material import anchor missing'
s = s.replace(service_import, service_import + "import 'package:flutter/services.dart';\\n", 1)
s = s.replace(
    "onPressed: () => _save(_count + 1),",
    "onPressed: () { HapticFeedback.lightImpact(); _save(_count + 1); },",
    1,
)
s = s.replace(
    "onPressed: _count == 0 ? null : () => _save(_count - 1),",
    "onPressed: _count == 0 ? null : () { HapticFeedback.selectionClick(); _save(_count - 1); },",
    1,
)

s = s.replace(
    '  int _count = 0;\n  bool _loading = true;',
    '  int _count = 0;\n  int _dailyTotal = 0;\n  bool _loading = true;',
    1,
)
s = s.replace(
    "      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)');\n      final rows = await db.query('tasbih_daily', where: 'day_key = ?', whereArgs: [_dayKey()], limit: 1);",
    "      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)');\n      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_state (id INTEGER PRIMARY KEY CHECK (id = 1), day_key TEXT NOT NULL, current_count INTEGER NOT NULL DEFAULT 0)');\n      final rows = await db.query('tasbih_daily', where: 'day_key = ?', whereArgs: [_dayKey()], limit: 1);\n      final stateRows = await db.query('tasbih_state', where: 'id = 1 AND day_key = ?', whereArgs: [_dayKey()], limit: 1);",
    1,
)
s = s.replace(
    "        _count = rows.isEmpty ? 0 : (rows.first['count'] as int? ?? 0);\n        _history = history;",
    "        _dailyTotal = rows.isEmpty ? 0 : (rows.first['count'] as int? ?? 0);\n        _count = stateRows.isEmpty ? 0 : (stateRows.first['current_count'] as int? ?? 0);\n        _history = history;",
    1,
)

start = s.index('  Future<void> _save(int next) async {')
end = s.index('  Future<void> _reset() async {', start)
new_save = """  Future<void> _save(int next, {bool reset = false}) async {
    final value = next < 0 ? 0 : next;
    try {
      final db = await LocalDatabase.instance.database;
      final today = _dayKey();
      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)');
      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_state (id INTEGER PRIMARY KEY CHECK (id = 1), day_key TEXT NOT NULL, current_count INTEGER NOT NULL DEFAULT 0)');
      await db.transaction((txn) async {
        final rows = await txn.query('tasbih_daily', where: 'day_key = ?', whereArgs: [today], limit: 1);
        final previousTotal = rows.isEmpty ? 0 : (rows.first['count'] as int? ?? 0);
        final dailyTotal = reset ? previousTotal : (previousTotal + value - _count).clamp(0, 1 << 31).toInt();
        await txn.insert('tasbih_daily', {
          'day_key': today, 'count': dailyTotal, 'updated_at': DateTime.now().toIso8601String(),
        }, conflictAlgorithm: ConflictAlgorithm.replace);
        await txn.insert('tasbih_state', {
          'id': 1, 'day_key': today, 'current_count': value,
        }, conflictAlgorithm: ConflictAlgorithm.replace);
      });
      await _load();
    } catch (e) {
      if (!mounted) return;
      setState(() { _dbMessage = 'গণনা সংরক্ষণ হয়নি। আবার চেষ্টা করুন।'; });
    }
  }

"""
s = s[:start] + new_save + s[end:]
s = s.replace("content: const Text('বর্তমান গণনা শূন্য হবে, তবে আজকের মোট হিসাব ও ইতিহাস অক্ষত থাকবে.'),", "content: const Text('বর্তমান গণনা শূন্য হবে, তবে আজকের মোট হিসাব ও ইতিহাস অক্ষত থাকবে.'),")
s = s.replace("if (ok == true) await _save(0);", "if (ok == true) await _save(0, reset: true);")
s = s.replace(
    "          Text('$_count', style: const TextStyle(fontSize: 64, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),\n          const SizedBox(height: 8),",
    "          Text('$_count', style: const TextStyle(fontSize: 64, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),\n          Text('আজ মোট: $_dailyTotal বার', style: const TextStyle(fontWeight: FontWeight.w600, color: FatihaColors.gold)),\n          const SizedBox(height: 8),",
    1,
)

assert 'int _dailyTotal = 0;' in s
assert 'tasbih_state' in s
assert 'reset: true' in s
assert 'আজ মোট: $_dailyTotal বার' in s
p.write_text(s)
print('Fixed Tasbih reset and cumulative daily history.')

assert "import 'package:flutter/services.dart';" in s
assert 'HapticFeedback.lightImpact()' in s
assert 'HapticFeedback.selectionClick()' in s
