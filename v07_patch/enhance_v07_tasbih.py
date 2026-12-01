from pathlib import Path
import re

p = Path('source/fatiha_android/lib/screens/tasbih_counter_screen.dart')
s = p.read_text()

if "import 'dart:math' as math;" not in s:
    s = s.replace("import 'package:flutter/material.dart';", "import 'dart:math' as math;\nimport 'package:flutter/material.dart';", 1)

s = s.replace("static const int _target = 100;", "int _target = 100;", 1)
s = s.replace(
    "final stateRows = await db.query('tasbih_state', where: 'id = 1 AND day_key = ?', whereArgs: [_dayKey()], limit: 1);",
    "final stateRows = await db.query('tasbih_state', where: 'id = 1 AND day_key = ?', whereArgs: [_dayKey()], limit: 1);\n      await db.execute('CREATE TABLE IF NOT EXISTS tasbih_settings (id INTEGER PRIMARY KEY CHECK (id = 1), target_count INTEGER NOT NULL DEFAULT 100)');\n      final settingRows = await db.query('tasbih_settings', where: 'id = 1', limit: 1);",
    1)
s = s.replace(
    "_count = stateRows.isEmpty ? 0 : (stateRows.first['current_count'] as int? ?? 0);\n        _history = history;",
    "_count = stateRows.isEmpty ? 0 : (stateRows.first['current_count'] as int? ?? 0);\n        _target = settingRows.isEmpty ? 100 : (settingRows.first['target_count'] as int? ?? 100);\n        if (_target < 1) _target = 100;\n        _history = history;",
    1)

s = s.replace("Future<void> _save(int next, {bool reset = false}) async {",
              "Future<void> _save(int next, {bool reset = false, bool completed = false}) async {", 1)
s = s.replace(
    "final dailyTotal = reset ? previousTotal : (previousTotal + value - _count).clamp(0, 1 << 31).toInt();",
    "final added = completed ? _target : (reset || value <= _count ? 0 : value - _count);\n        final dailyTotal = previousTotal + added;",
    1)

insert = r'''
  Future<void> _tap() async {
    HapticFeedback.lightImpact();
    if (_count + 1 >= _target) {
      await _save(0, completed: true);
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('আলহামদুলিল্লাহ! $_target বার লক্ষ্য পূর্ণ হয়েছে।')),
      );
    } else {
      await _save(_count + 1);
    }
  }

  Future<void> _setTarget() async {
    final value = await showDialog<int>(
      context: context,
      builder: (_) => _TasbihTargetDialog(initialTarget: _target),
    );
    if (!mounted || value == null) return;
    final db = await LocalDatabase.instance.database;
    await db.execute('CREATE TABLE IF NOT EXISTS tasbih_settings (id INTEGER PRIMARY KEY CHECK (id = 1), target_count INTEGER NOT NULL DEFAULT 100)');
    await db.insert('tasbih_settings', {'id': 1, 'target_count': value}, conflictAlgorithm: ConflictAlgorithm.replace);
    if (mounted) setState(() => _target = value);
  }

  Widget _beadRing() {
    const size = 270.0;
    const beadCount = 28;
    const radius = 119.0;
    return SizedBox(width: size, height: size, child: Stack(alignment: Alignment.center, children: [
      ...List.generate(beadCount, (i) {
        final angle = 2 * math.pi * i / beadCount - math.pi / 2;
        return Positioned(
          left: size / 2 + radius * math.cos(angle) - 7,
          top: size / 2 + radius * math.sin(angle) - 7,
          child: Container(width: 14, height: 14, decoration: BoxDecoration(
            shape: BoxShape.circle,
            gradient: const LinearGradient(colors: [Color(0xFFFFE8B5), Color(0xFF98702F)]),
            border: Border.all(color: const Color(0xFFFFF3D6), width: 1),
            boxShadow: const [BoxShadow(color: Color(0x33000000), blurRadius: 3, offset: Offset(1, 2))],
          )),
        );
      }),
      Container(width: 220, height: 220, padding: const EdgeInsets.all(7),
        decoration: const BoxDecoration(shape: BoxShape.circle, gradient: LinearGradient(
          colors: [Color(0xFFFFE8B5), Color(0xFFB98A46)]),
          boxShadow: [BoxShadow(color: Color(0x33000000), blurRadius: 14, offset: Offset(0, 7))]),
        child: Container(decoration: BoxDecoration(shape: BoxShape.circle,
          color: FatihaColors.emerald, border: Border.all(color: const Color(0xFFFFE6AE), width: 2)),
          child: Material(color: Colors.transparent, shape: const CircleBorder(),
            child: InkWell(customBorder: const CircleBorder(), onTap: _tap,
              child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                const Icon(Icons.touch_app_rounded, size: 38, color: Color(0xFFFFE6AE)),
                const SizedBox(height: 8),
                Text('$_count', style: const TextStyle(fontSize: 54, fontWeight: FontWeight.bold, color: Colors.white)),
                const Text('ট্যাপ করুন', style: TextStyle(fontSize: 17, color: Color(0xFFFFE6AE), fontWeight: FontWeight.w600)),
              ]))))),
    ]));
  }
'''
s = s.replace("  Future<void> _reset() async {", insert + "  Future<void> _reset() async {", 1)

# Replace the old circular counter with the decorative bead ring.
pattern = re.compile(r"          SizedBox\(width: 190, height: 190, child: FilledButton\(.*?          \)\),\n", re.S)
replacement = "          _beadRing(),\n"
s, n = pattern.subn(replacement, s, count=1)
assert n == 1, 'Could not replace original Tasbih tap button'

s = s.replace("Text('লক্ষ্য: $_target বার', style: const TextStyle(color: FatihaColors.muted)),",
              "Row(mainAxisAlignment: MainAxisAlignment.center, children: [\n            Text('লক্ষ্য: $_target বার', style: const TextStyle(color: FatihaColors.muted)),\n            IconButton(tooltip: 'লক্ষ্য পরিবর্তন', onPressed: _setTarget, icon: const Icon(Icons.edit, size: 18)),\n          ]),", 1)
s = s.replace("onPressed: () => _save(_count + 1),", "onPressed: _tap,", 1)

assert "int _target = 100;" in s
assert "Future<void> _setTarget()" in s
assert "_beadRing()" in s
assert "completed: true" in s
assert "tasbih_settings" in s

dialog_class = r'''
class _TasbihTargetDialog extends StatefulWidget {
  const _TasbihTargetDialog({required this.initialTarget});

  final int initialTarget;

  @override
  State<_TasbihTargetDialog> createState() => _TasbihTargetDialogState();
}

class _TasbihTargetDialogState extends State<_TasbihTargetDialog> {
  late final TextEditingController _controller;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController(text: widget.initialTarget.toString());
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _save() {
    final value = int.tryParse(_controller.text.trim());
    if (value == null || value < 1 || value > 1000000) return;
    Navigator.of(context).pop(value);
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('নিজের লক্ষ্য নির্ধারণ করুন'),
    content: TextField(
      controller: _controller,
      autofocus: true,
      keyboardType: TextInputType.number,
      decoration: const InputDecoration(
        labelText: 'কতবার পড়তে চান?',
        hintText: 'যেমন ৩৩, ১০০, ৫০০',
      ),
      onSubmitted: (_) => _save(),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.of(context).pop(),
        child: const Text('বাতিল'),
      ),
      FilledButton(
        onPressed: _save,
        child: const Text('সংরক্ষণ'),
      ),
    ],
  );
}

'''
s += "\\n\\n" + dialog_class

p.write_text(s)
print('Enhanced Tasbih with bead-ring design, editable target, auto-reset, cumulative daily totals.')
