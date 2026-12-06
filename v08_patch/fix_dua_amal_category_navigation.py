from pathlib import Path

screen = Path("source/fatiha_android/lib/screens/dua_amal_screen.dart")
s = screen.read_text(encoding="utf-8")

old = """  Widget _chip(String label, String? value) => Padding(padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 7),
    child: ChoiceChip(label: Text(label), selected: _category == value,
      onSelected: (_) { _category = value; _refreshItems(); }, selectedColor: FatihaColors.mist));"""
new = """  void _selectCategory(String? value) {
    if (_category == value) return;
    setState(() {
      _category = value;
      _itemsFuture = _load();
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.jumpTo(0);
      }
    });
  }

  Widget _chip(String label, String? value) => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 7),
    child: ChoiceChip(
      label: Text(label),
      selected: _category == value,
      onSelected: (selected) {
        if (selected) _selectCategory(value);
      },
      selectedColor: FatihaColors.mist,
    ),
  );"""
if old not in s:
    raise SystemExit("Category chip source block not found; refusing unsafe patch.")
s = s.replace(old, new, 1)
screen.write_text(s, encoding="utf-8")

repo = Path("source/fatiha_android/lib/repositories/content_repository.dart")
r = repo.read_text(encoding="utf-8")
old_q = "if (category != null) { clauses.add('category = ?'); args.add(category); }"
new_q = "if (category != null) { clauses.add('TRIM(category) = TRIM(?)'); args.add(category.trim()); }"
if old_q not in r:
    raise SystemExit("Category query source block not found; refusing unsafe patch.")
r = r.replace(old_q, new_q, 1)
repo.write_text(r, encoding="utf-8")
print("Dua & Amal category tap/filter patch applied.")
