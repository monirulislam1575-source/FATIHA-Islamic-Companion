from pathlib import Path

project = Path("source/fatiha_android")
db_path = project / "lib/data/local_database.dart"
db = db_path.read_text(encoding="utf-8")

if "static const _version = 5;" not in db and "static const _version = 6;" not in db:
    raise SystemExit("Unexpected database version; refusing unsafe migration patch.")
db = db.replace("static const _version = 5;", "static const _version = 6;", 1)

if "static Future<void> _ensureContentColumns(Database db)" not in db:
    marker = "  Future<Database> get database async {"
    helper = """  static Future<void> _ensureContentColumns(Database db) async {
    const columns = <String, String>{
      'category': "TEXT NOT NULL DEFAULT ''",
      'title_bn': "TEXT NOT NULL DEFAULT ''",
      'arabic_text': "TEXT NOT NULL DEFAULT ''",
      'transliteration_bn': "TEXT NOT NULL DEFAULT ''",
      'meaning_bn': "TEXT NOT NULL DEFAULT ''",
      'fadilat_bn': "TEXT NOT NULL DEFAULT ''",
      'source_reference': "TEXT NOT NULL DEFAULT ''",
      'authenticity_note': "TEXT NOT NULL DEFAULT ''",
      'is_favorite': "INTEGER NOT NULL DEFAULT 0",
      'audio_url': "TEXT NOT NULL DEFAULT ''",
      'audio_local_path': "TEXT NOT NULL DEFAULT ''",
      'audio_license_note': "TEXT NOT NULL DEFAULT ''",
    };
    final info = await db.rawQuery('PRAGMA table_info(islamic_content)');
    final existing = info.map((row) => row['name'] as String).toSet();
    for (final entry in columns.entries) {
      if (!existing.contains(entry.key)) {
        await db.execute(
          'ALTER TABLE islamic_content ADD COLUMN ' + entry.key + ' ' + entry.value,
        );
      }
    }
  }

"""
    if marker not in db:
        raise SystemExit("Could not locate database getter.")
    db = db.replace(marker, helper + marker, 1)

if "if (oldVersion < 6)" not in db:
    marker = """        if (oldVersion < 5) {
          await db.execute('''CREATE TABLE tasbih_daily (day_key TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL)''');
        }"""
    replacement = marker + """
        if (oldVersion < 6) {
          await _ensureContentColumns(db);
        }"""
    if marker not in db:
        raise SystemExit("Could not locate v5 migration block.")
    db = db.replace(marker, replacement, 1)

if "onOpen: (db) async => _ensureContentColumns(db)," not in db:
    closing = """      },
      );
      await seedDailyAdhkar(db);"""
    if closing not in db:
        raise SystemExit("Could not locate database callback closing block.")
    db = db.replace(closing, """      },
      onOpen: (db) async => _ensureContentColumns(db),
      );
      await seedDailyAdhkar(db);""", 1)

db_path.write_text(db, encoding="utf-8")

repo_path = project / "lib/repositories/content_repository.dart"
repo = repo_path.read_text(encoding="utf-8")
repo = repo.replace(
"""    await db.update('islamic_content', values, where: 'id = ?', whereArgs: [content.id]);""",
"""    final changed = await db.update('islamic_content', values, where: 'id = ?', whereArgs: [content.id]);
    if (changed == 0) throw StateError('No content row found for id ' + content.id.toString());""",
1)
repo_path.write_text(repo, encoding="utf-8")

screen_path = project / "lib/screens/dua_amal_screen.dart"
screen = screen_path.read_text(encoding="utf-8")
old = """      if (item == null) {
        await _repo.add(result);
      } else {
        await _repo.update(result);
      }
      if (mounted) _refreshItems();
    } catch (_) {
      _message('কন্টেন্ট সংরক্ষণ করা যায়নি। আবার চেষ্টা করুন।');
    }"""
new = """      if (item == null) {
        await _repo.add(result);
      } else {
        await _repo.update(result);
      }
      if (mounted) {
        _refreshItems();
        _message(item == null ? 'কন্টেন্ট সংরক্ষণ হয়েছে।' : 'কন্টেন্ট আপডেট হয়েছে।');
      }
    } catch (error, stackTrace) {
      debugPrint('FATIHA content save failed: ' + error.toString() + '\\n' + stackTrace.toString());
      _message('সংরক্ষণ ব্যর্থ: ' + error.toString());
    }"""
if old not in screen:
    raise SystemExit("Could not locate save handler.")
screen = screen.replace(old, new, 1)
old = """      } catch (_) {
        _message('কন্টেন্ট মুছে ফেলা যায়নি। আবার চেষ্টা করুন。');
      }"""
new = """      } catch (error, stackTrace) {
        debugPrint('FATIHA content delete failed: ' + error.toString() + '\\n' + stackTrace.toString());
        _message('মুছে ফেলা ব্যর্থ: ' + error.toString());
      }"""
if old not in screen:
    raise SystemExit("Could not locate delete error handler.")
screen = screen.replace(old, new, 1)
screen_path.write_text(screen, encoding="utf-8")

print("Applied SQLite schema-repair migration v6 and visible Add/Edit/Delete diagnostics.")
