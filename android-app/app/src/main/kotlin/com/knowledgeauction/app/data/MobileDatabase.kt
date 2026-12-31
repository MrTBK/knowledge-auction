package com.knowledgeauction.app.data

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.webkit.JavascriptInterface
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.text.Normalizer
import java.util.UUID
import java.util.zip.GZIPInputStream

class MobileDatabase(
  private val context: Context,
  private val onMinimize: (() -> Unit)? = null,
) {

  companion object {
    private const val ASSET_DB_VERSION = 4
  }

  private val dbLock = Any()
  private var cachedDb: SQLiteDatabase? = null

  private fun extractAssetDb(targetFile: File) {
    val tmpFile = File(targetFile.parentFile, "${targetFile.name}.extract")
    context.assets.open("ka_mobile.bin").use { rawIn ->
      GZIPInputStream(rawIn).use { gzIn ->
        FileOutputStream(tmpFile).use { out ->
          val buf = ByteArray(65536)
          while (true) {
            val read = gzIn.read(buf)
            if (read <= 0) break
            out.write(buf, 0, read)
          }
        }
      }
    }
    if (targetFile.exists()) targetFile.delete()
    tmpFile.renameTo(targetFile)
  }

  private fun deleteSqliteWalShm(dbFile: File) {
    File("${dbFile.absolutePath}-wal").delete()
    File("${dbFile.absolutePath}-shm").delete()
  }

  private fun getDbVersion(dbFile: File): Int {
    return try {
      SQLiteDatabase.openDatabase(dbFile.absolutePath, null, SQLiteDatabase.OPEN_READONLY).use { oldDb ->
        oldDb.rawQuery("PRAGMA user_version", null).use { c ->
          if (c.moveToFirst()) c.getInt(0) else 0
        }
      }
    } catch (_: Exception) {
      0
    }
  }

  private fun getDb(): SQLiteDatabase {
    synchronized(dbLock) {
      cachedDb?.let { if (it.isOpen) return it }
      val dbFile: File = context.getDatabasePath("ka_mobile.db")
      dbFile.parentFile?.mkdirs()

      if (!dbFile.exists() || dbFile.length() < 1024L) {
        deleteSqliteWalShm(dbFile)
        extractAssetDb(dbFile)
      } else if (getDbVersion(dbFile) < ASSET_DB_VERSION) {
        val upgradeFile = File(dbFile.parentFile, "ka_mobile_upgrade.db")
        deleteSqliteWalShm(upgradeFile)
        extractAssetDb(upgradeFile)

        // Preserve saved games, match history, custom categories, usage counts, and host custom questions
        try {
          SQLiteDatabase.openDatabase(upgradeFile.absolutePath, null, SQLiteDatabase.OPEN_READWRITE).use { newDb ->
            newDb.execSQL("ATTACH DATABASE ? AS old_db", arrayOf(dbFile.absolutePath))
            newDb.beginTransaction()
            try {
              newDb.execSQL(
                """
                INSERT OR REPLACE INTO games (
                  id, status, team1_name, team2_name, team1_score, team2_score,
                  timer_seconds, rounds_played, winner, state_json, created_at, updated_at, finished_at
                )
                SELECT
                  id, status, team1_name, team2_name, team1_score, team2_score,
                  timer_seconds, rounds_played, winner, state_json, created_at, updated_at, finished_at
                FROM old_db.games
                """.trimIndent(),
              )
              newDb.execSQL(
                """
                INSERT OR IGNORE INTO categories (id, slug, name_en, name_ar, icon, sort_order)
                SELECT id, slug, name_en, name_ar, icon, sort_order
                FROM old_db.categories
                """.trimIndent(),
              )
              newDb.execSQL(
                """
                UPDATE questions
                SET usage_count = COALESCE(
                  (SELECT o.usage_count FROM old_db.questions o WHERE o.id = questions.id),
                  usage_count
                )
                """.trimIndent(),
              )
              val bundledIds = HashSet<String>()
              newDb.rawQuery("SELECT id FROM questions", null).use { c ->
                while (c.moveToNext()) bundledIds.add(c.getString(0))
              }
              newDb.rawQuery(
                "SELECT id, category_id, difficulty, prompt_ar, prompt_norm, refs_json, explanation, validation_note, source, usage_count, is_active FROM old_db.questions WHERE id LIKE 'q-custom-%' OR source IN ('manual', 'import', 'custom')",
                null,
              ).use { qc ->
                while (qc.moveToNext()) {
                  val qid = qc.getString(0)
                  if (bundledIds.contains(qid)) continue
                  val oldRefs = JSONArray(qc.getString(5))
                  val ansArr = JSONArray()
                  if (oldRefs.length() > 0) {
                    val idxList = (0 until oldRefs.length()).map { oldRefs.getInt(it).toString() }
                    val ph = idxList.joinToString(",") { "?" }
                    newDb.rawQuery(
                      "SELECT idx, aid, ar, en, al, sid FROM old_db.ans WHERE idx IN ($ph)",
                      idxList.toTypedArray(),
                    ).use { ac ->
                      val byOldIdx = HashMap<Int, JSONObject>()
                      while (ac.moveToNext()) {
                        byOldIdx[ac.getInt(0)] = JSONObject().apply {
                          put("id", ac.getString(1))
                          put("canonicalAr", ac.getString(2))
                          put("canonicalEn", ac.getString(3))
                          put("aliases", JSONArray(ac.getString(4)))
                          put("sourceId", ac.getString(5))
                        }
                      }
                      for (i in 0 until oldRefs.length()) {
                        byOldIdx[oldRefs.getInt(i)]?.let { ansArr.put(it) }
                      }
                    }
                  }
                  if (ansArr.length() == 0) continue
                  val newRefsJson = insertAnswerEntities(newDb, ansArr)
                  val qCv = ContentValues().apply {
                    put("id", qid)
                    put("category_id", qc.getString(1))
                    put("difficulty", qc.getString(2))
                    put("prompt_ar", qc.getString(3))
                    put("prompt_norm", qc.getString(4))
                    put("refs_json", newRefsJson)
                    put("answer_count", ansArr.length())
                    put("explanation", qc.getString(6) ?: "")
                    put("validation_note", qc.getString(7) ?: "")
                    put("source", qc.getString(8) ?: "manual")
                    put("usage_count", qc.getInt(9))
                    put("is_active", qc.getInt(10))
                  }
                  newDb.insertWithOnConflict("questions", null, qCv, SQLiteDatabase.CONFLICT_REPLACE)
                }
              }
              newDb.setTransactionSuccessful()
            } finally {
              newDb.endTransaction()
            }
            newDb.execSQL("DETACH DATABASE old_db")
          }
        } catch (_: Exception) {
          // If old DB schema is unreadable, still finish upgrading the question database safely
        }

        deleteSqliteWalShm(dbFile)
        dbFile.delete()
        upgradeFile.renameTo(dbFile)
        deleteSqliteWalShm(upgradeFile)
      }

      val db = SQLiteDatabase.openDatabase(dbFile.absolutePath, null, SQLiteDatabase.OPEN_READWRITE)
      db.enableWriteAheadLogging()
      cachedDb = db
      return db
    }
  }

  private fun normalizeAr(input: String): String {
    if (input.isBlank()) return ""
    var s = Normalizer.normalize(input, Normalizer.Form.NFKC).trim()
    s = s.replace(Regex("[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06DC\\u06DF-\\u06E8\\u06EA-\\u06ED\\u0640]"), "")
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ٱ', 'ا')
      .replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    s = s.lowercase()
    s = s.replace(Regex("[\\u060C\\u061B\\u061F.,!?;:'\"()\\[\\]{}\\-_/\\\\|«»<>@#\$%^&*+=~`]"), " ")
    return s.replace(Regex("\\s+"), " ").trim()
  }

  private fun resolveAnswers(db: SQLiteDatabase, refsJson: String): JSONArray {
    val refs = JSONArray(refsJson)
    val out = JSONArray()
    if (refs.length() == 0) return out

    val indices = mutableListOf<Int>()
    for (i in 0 until refs.length()) {
      indices.add(refs.getInt(i))
    }
    val placeholders = indices.joinToString(",") { "?" }
    val args = indices.map { it.toString() }.toTypedArray()
    val byIdx = HashMap<Int, JSONObject>(indices.size)

    db.rawQuery("SELECT idx, aid, ar, en, al, sid FROM ans WHERE idx IN ($placeholders)", args).use { c ->
      while (c.moveToNext()) {
        val idx = c.getInt(0)
        val obj = JSONObject()
        obj.put("id", c.getString(1))
        obj.put("canonicalAr", c.getString(2))
        val en = c.getString(3)
        if (!en.isNullOrEmpty()) obj.put("canonicalEn", en)
        obj.put("aliases", JSONArray(c.getString(4) ?: "[]"))
        val sid = c.getString(5)
        if (!sid.isNullOrEmpty()) obj.put("sourceId", sid)
        byIdx[idx] = obj
      }
    }

    for (idx in indices) {
      byIdx[idx]?.let { out.put(it) }
    }
    return out
  }

  private fun questionRowToJson(
    db: SQLiteDatabase,
    id: String,
    categoryId: String,
    difficulty: String,
    promptAr: String,
    refsJson: String,
    explanation: String?,
    validationNote: String?,
    source: String?,
    usageCount: Int
  ): JSONObject {
    val obj = JSONObject()
    obj.put("id", id)
    obj.put("categoryId", categoryId)
    obj.put("difficulty", difficulty)
    obj.put("promptAr", promptAr)
    obj.put("answers", resolveAnswers(db, refsJson))
    if (!explanation.isNullOrEmpty()) obj.put("explanation", explanation)
    if (!validationNote.isNullOrEmpty()) obj.put("validationNote", validationNote)
    if (!source.isNullOrEmpty()) {
      if (source.startsWith("[")) {
        obj.put("sources", JSONArray(source))
      } else {
        obj.put("source", source)
      }
    }
    obj.put("verificationStatus", "VERIFIED")
    obj.put("usageCount", usageCount)
    return obj
  }

  @JavascriptInterface
  fun healthJson(): String = synchronized(dbLock) {
    val db = getDb()
    var cats = 0
    var qs = 0
    db.rawQuery("SELECT COUNT(*) FROM categories", null).use { if (it.moveToFirst()) cats = it.getInt(0) }
    db.rawQuery("SELECT COUNT(*) FROM questions WHERE is_active = 1", null).use { if (it.moveToFirst()) qs = it.getInt(0) }
    JSONObject().apply {
      put("ok", true)
      put("categoriesCount", cats)
      put("questionsCount", qs)
    }.toString()
  }

  @JavascriptInterface
  fun getCategoriesJson(): String = synchronized(dbLock) {
    val db = getDb()
    val sql = """
      SELECT c.id, c.slug, c.name_en, c.name_ar, c.icon, c.sort_order,
        SUM(CASE WHEN q.is_active = 1 AND q.difficulty = 'easy' THEN 1 ELSE 0 END),
        SUM(CASE WHEN q.is_active = 1 AND q.difficulty = 'medium' THEN 1 ELSE 0 END),
        SUM(CASE WHEN q.is_active = 1 AND q.difficulty = 'hard' THEN 1 ELSE 0 END),
        SUM(CASE WHEN q.is_active = 1 THEN 1 ELSE 0 END)
      FROM categories c
      LEFT JOIN questions q ON q.category_id = c.id
      GROUP BY c.id
      ORDER BY c.sort_order ASC, c.name_en ASC
    """.trimIndent()
    val arr = JSONArray()
    db.rawQuery(sql, null).use { c ->
      while (c.moveToNext()) {
        val counts = JSONObject().apply {
          put("easy", c.getInt(6))
          put("medium", c.getInt(7))
          put("hard", c.getInt(8))
          put("total", c.getInt(9))
        }
        val cat = JSONObject().apply {
          put("id", c.getString(0))
          put("slug", c.getString(1))
          put("nameEn", c.getString(2))
          put("nameAr", c.getString(3))
          put("icon", c.getString(4))
          put("sortOrder", c.getInt(5))
          put("questionCounts", counts)
        }
        arr.put(cat)
      }
    }
    arr.toString()
  }

  @JavascriptInterface
  fun createCategoryJson(json: String): String = synchronized(dbLock) {
    return try {
      val obj = JSONObject(json)
      val id = obj.getString("id").trim()
      val slug = obj.optString("slug", id).ifBlank { id }
      val nameEn = obj.getString("nameEn").trim()
      val nameAr = obj.getString("nameAr").trim()
      val icon = obj.optString("icon", "Folder").ifBlank { "Folder" }
      val sortOrder = obj.optInt("sortOrder", 100)
      val db = getDb()
      val cv = ContentValues().apply {
        put("id", id)
        put("slug", slug)
        put("name_en", nameEn)
        put("name_ar", nameAr)
        put("icon", icon)
        put("sort_order", sortOrder)
      }
      db.insertWithOnConflict("categories", null, cv, SQLiteDatabase.CONFLICT_REPLACE)
      JSONObject().apply {
        put("id", id)
        put("slug", slug)
        put("nameEn", nameEn)
        put("nameAr", nameAr)
        put("icon", icon)
        put("sortOrder", sortOrder)
      }.toString()
    } catch (e: Exception) {
      JSONObject().put("error", e.message ?: "Failed to save category").toString()
    }
  }

  @JavascriptInterface
  fun listQuestionsJson(
    categoryId: String,
    difficulty: String,
    search: String,
    limit: Int,
    offset: Int
  ): String = synchronized(dbLock) {
    val db = getDb()
    val conds = mutableListOf("is_active = 1")
    val args = mutableListOf<String>()
    if (categoryId.isNotBlank()) {
      conds.add("category_id = ?")
      args.add(categoryId)
    }
    if (difficulty.isNotBlank()) {
      conds.add("difficulty = ?")
      args.add(difficulty)
    }
    if (search.isNotBlank()) {
      conds.add("(prompt_ar LIKE ? OR prompt_norm LIKE ?)")
      args.add("%${search.trim()}%")
      args.add("%${normalizeAr(search)}%")
    }
    val where = conds.joinToString(" AND ")
    var total = 0
    db.rawQuery("SELECT COUNT(*) FROM questions WHERE $where", args.toTypedArray()).use { c ->
      if (c.moveToFirst()) total = c.getInt(0)
    }

    val safeLimit = limit.coerceIn(1, 100)
    val safeOffset = offset.coerceAtLeast(0)
    val items = JSONArray()
    val qArgs = args + listOf(safeLimit.toString(), safeOffset.toString())
    db.rawQuery(
      "SELECT id, category_id, difficulty, prompt_ar, refs_json, explanation, validation_note, source, usage_count FROM questions WHERE $where ORDER BY category_id, difficulty, id LIMIT ? OFFSET ?",
      qArgs.toTypedArray()
    ).use { c ->
      while (c.moveToNext()) {
        items.put(
          questionRowToJson(
            db,
            c.getString(0),
            c.getString(1),
            c.getString(2),
            c.getString(3),
            c.getString(4),
            c.getString(5),
            c.getString(6),
            c.getString(7),
            c.getInt(8)
          )
        )
      }
    }
    JSONObject().apply {
      put("items", items)
      put("total", total)
    }.toString()
  }

  private fun insertAnswerEntities(db: SQLiteDatabase, answersArr: JSONArray): String {
    var nextIdx = 0
    db.rawQuery("SELECT COALESCE(MAX(idx), -1) + 1 FROM ans", null).use { c ->
      if (c.moveToFirst()) nextIdx = c.getInt(0)
    }
    val refs = JSONArray()
    for (i in 0 until answersArr.length()) {
      val a = answersArr.getJSONObject(i)
      val idx = nextIdx++
      val cv = ContentValues().apply {
        put("idx", idx)
        put("aid", a.optString("id", "ans-$idx"))
        put("ar", a.getString("canonicalAr").trim())
        put("en", a.optString("canonicalEn", ""))
        put("al", a.optJSONArray("aliases")?.toString() ?: "[]")
        put("sid", a.optString("sourceId", ""))
      }
      db.insert("ans", null, cv)
      refs.put(idx)
    }
    return refs.toString()
  }

  @JavascriptInterface
  fun saveQuestionJson(json: String): String = synchronized(dbLock) {
    return try {
      val q = JSONObject(json)
      val prompt = q.getString("promptAr").trim()
      if (!prompt.startsWith("كم تقدر تذكر")) {
        return JSONObject().put("error", "Arabic prompt must start with كم تقدر تذكر").toString()
      }
      val answers = q.getJSONArray("answers")
      if (answers.length() == 0) {
        return JSONObject().put("error", "At least one answer is required").toString()
      }
      val db = getDb()
      val id = q.optString("id", "").ifBlank { "q-custom-${UUID.randomUUID().toString().take(8)}" }
      val refsJson = insertAnswerEntities(db, answers)
      val cv = ContentValues().apply {
        put("id", id)
        put("category_id", q.getString("categoryId"))
        put("difficulty", q.getString("difficulty"))
        put("prompt_ar", prompt)
        put("prompt_norm", normalizeAr(prompt))
        put("refs_json", refsJson)
        put("answer_count", answers.length())
        put("explanation", q.optString("explanation", ""))
        put("validation_note", q.optString("validationNote", ""))
        put("source", q.optString("source", "manual"))
        put("usage_count", q.optInt("usageCount", 0))
        put("is_active", 1)
      }
      db.insertWithOnConflict("questions", null, cv, SQLiteDatabase.CONFLICT_REPLACE)
      q.put("id", id)
      q.toString()
    } catch (e: Exception) {
      JSONObject().put("error", e.message ?: "Failed to save question").toString()
    }
  }

  @JavascriptInterface
  fun deleteQuestion(id: String): Boolean = synchronized(dbLock) {
    getDb().delete("questions", "id = ?", arrayOf(id)) > 0
  }

  @JavascriptInterface
  fun getRandomUnusedQuestionJson(
    categoryId: String,
    difficulty: String,
    excludeIdsJson: String
  ): String = synchronized(dbLock) {
    val db = getDb()
    val excludeArr = JSONArray(excludeIdsJson)
    val excludeSet = HashSet<String>(excludeArr.length())
    for (i in 0 until excludeArr.length()) {
      excludeSet.add(excludeArr.getString(i))
    }

    val candidates = mutableListOf<String>()
    db.rawQuery(
      "SELECT id FROM questions WHERE category_id = ? AND difficulty = ? AND is_active = 1",
      arrayOf(categoryId, difficulty)
    ).use { c ->
      while (c.moveToNext()) {
        val qid = c.getString(0)
        if (!excludeSet.contains(qid)) candidates.add(qid)
      }
    }
    if (candidates.isEmpty()) return "null"

    val pickedId = candidates.random()
    db.execSQL("UPDATE questions SET usage_count = usage_count + 1 WHERE id = ?", arrayOf(pickedId))
    db.rawQuery(
      "SELECT id, category_id, difficulty, prompt_ar, refs_json, explanation, validation_note, source, usage_count FROM questions WHERE id = ?",
      arrayOf(pickedId)
    ).use { c ->
      if (!c.moveToFirst()) return "null"
      return questionRowToJson(
        db,
        c.getString(0),
        c.getString(1),
        c.getString(2),
        c.getString(3),
        c.getString(4),
        c.getString(5),
        c.getString(6),
        c.getString(7),
        c.getInt(8)
      ).toString()
    }
  }

  @JavascriptInterface
  fun getExhaustedCombosJson(categoryIdsJson: String, excludeIdsJson: String): String = synchronized(dbLock) {
    val db = getDb()
    val catArr = JSONArray(categoryIdsJson)
    val excludeArr = JSONArray(excludeIdsJson)
    val excludeSet = HashSet<String>(excludeArr.length())
    for (i in 0 until excludeArr.length()) excludeSet.add(excludeArr.getString(i))

    val out = JSONObject()
    val diffs = listOf("easy", "medium", "hard")
    for (i in 0 until catArr.length()) {
      val catId = catArr.getString(i)
      for (d in diffs) {
        var hasUnused = false
        db.rawQuery(
          "SELECT id FROM questions WHERE category_id = ? AND difficulty = ? AND is_active = 1",
          arrayOf(catId, d)
        ).use { c ->
          while (c.moveToNext()) {
            if (!excludeSet.contains(c.getString(0))) {
              hasUnused = true
              break
            }
          }
        }
        if (!hasUnused) out.put("$catId:$d", true)
      }
    }
    out.toString()
  }

  @JavascriptInterface
  fun exportQuestionsJson(categoryId: String): String = synchronized(dbLock) {
    val db = getDb()
    val cats = JSONArray(getCategoriesJson())
    val outCats = JSONArray()
    for (i in 0 until cats.length()) {
      val c = cats.getJSONObject(i)
      if (categoryId.isBlank() || c.getString("id") == categoryId) outCats.put(c)
    }

    val qs = JSONArray()
    val sql = if (categoryId.isBlank()) {
      "SELECT id, category_id, difficulty, prompt_ar, refs_json, explanation, validation_note, source, usage_count FROM questions WHERE is_active = 1 LIMIT 5000"
    } else {
      "SELECT id, category_id, difficulty, prompt_ar, refs_json, explanation, validation_note, source, usage_count FROM questions WHERE is_active = 1 AND category_id = ?"
    }
    val args = if (categoryId.isBlank()) null else arrayOf(categoryId)
    db.rawQuery(sql, args).use { c ->
      while (c.moveToNext()) {
        qs.put(
          questionRowToJson(
            db,
            c.getString(0),
            c.getString(1),
            c.getString(2),
            c.getString(3),
            c.getString(4),
            c.getString(5),
            c.getString(6),
            c.getString(7),
            c.getInt(8)
          )
        )
      }
    }
    JSONObject().apply {
      put("categories", outCats)
      put("questions", qs)
    }.toString()
  }

  @JavascriptInterface
  fun importQuestionsJson(payloadJson: String): String = synchronized(dbLock) {
    val db = getDb()
    val payload = JSONObject(payloadJson)
    var catsUpserted = 0
    var inserted = 0
    var dups = 0
    val rejected = JSONArray()

    val existingNorms = HashMap<String, String>()
    db.rawQuery("SELECT id, prompt_norm FROM questions", null).use { c ->
      while (c.moveToNext()) existingNorms[c.getString(1)] = c.getString(0)
    }

    db.beginTransaction()
    try {
      val cats = payload.optJSONArray("categories")
      if (cats != null) {
        for (i in 0 until cats.length()) {
          val cat = cats.getJSONObject(i)
          createCategoryJson(cat.toString())
          catsUpserted++
        }
      }
      val qs = payload.getJSONArray("questions")
      for (i in 0 until qs.length()) {
        val q = qs.getJSONObject(i)
        val id = q.optString("id", "")
        val prompt = q.optString("promptAr", "").trim()
        val answers = q.optJSONArray("answers")
        if (id.isBlank() || !prompt.startsWith("كم تقدر تذكر") || answers == null || answers.length() == 0) {
          rejected.put(JSONObject().put("id", id).put("promptAr", prompt).put("reason", "Invalid format or empty answers"))
          continue
        }
        val norm = normalizeAr(prompt)
        val existingId = existingNorms[norm]
        if (existingId != null && existingId != id) {
          dups++
          continue
        }
        existingNorms[norm] = id
        val refsJson = insertAnswerEntities(db, answers)
        val cv = ContentValues().apply {
          put("id", id)
          put("category_id", q.getString("categoryId"))
          put("difficulty", q.getString("difficulty"))
          put("prompt_ar", prompt)
          put("prompt_norm", norm)
          put("refs_json", refsJson)
          put("answer_count", answers.length())
          put("explanation", q.optString("explanation", ""))
          put("validation_note", q.optString("validationNote", ""))
          put("source", q.optString("source", "import"))
          put("usage_count", q.optInt("usageCount", 0))
          put("is_active", 1)
        }
        db.insertWithOnConflict("questions", null, cv, SQLiteDatabase.CONFLICT_REPLACE)
        inserted++
      }
      db.setTransactionSuccessful()
    } finally {
      db.endTransaction()
    }

    return JSONObject().apply {
      put("categoriesUpserted", catsUpserted)
      put("questionsInserted", inserted)
      put("duplicatesSkipped", dups)
      put("invalidRejected", rejected)
    }.toString()
  }

  @JavascriptInterface
  fun listGamesJson(): String = synchronized(dbLock) {
    val db = getDb()
    val arr = JSONArray()
    db.rawQuery(
      "SELECT id, status, team1_name, team2_name, team1_score, team2_score, timer_seconds, rounds_played, winner, created_at, updated_at, finished_at FROM games ORDER BY updated_at DESC",
      null
    ).use { c ->
      while (c.moveToNext()) {
        val obj = JSONObject().apply {
          put("id", c.getString(0))
          put("status", c.getString(1))
          put("team1Name", c.getString(2))
          put("team2Name", c.getString(3))
          put("team1Score", c.getInt(4))
          put("team2Score", c.getInt(5))
          put("timerSeconds", c.getInt(6))
          put("roundsPlayed", c.getInt(7))
          val w = c.getString(8)
          put("winner", if (w.isNullOrEmpty()) JSONObject.NULL else w)
          put("createdAt", c.getString(9))
          put("updatedAt", c.getString(10))
          val fin = c.getString(11)
          if (!fin.isNullOrEmpty()) put("finishedAt", fin)
        }
        arr.put(obj)
      }
    }
    arr.toString()
  }

  @JavascriptInterface
  fun getGameJson(id: String): String = synchronized(dbLock) {
    getDb().rawQuery("SELECT state_json FROM games WHERE id = ?", arrayOf(id)).use { c ->
      if (c.moveToFirst()) c.getString(0) else "null"
    }
  }

  @JavascriptInterface
  fun saveGameJson(gameJson: String, winner: String) = synchronized(dbLock) {
    val g = JSONObject(gameJson)
    val teams = g.getJSONObject("teams")
    val t1 = teams.getJSONObject("team1")
    val t2 = teams.getJSONObject("team2")
    val config = g.getJSONObject("config")
    val rounds = g.getJSONArray("rounds")

    val cv = ContentValues().apply {
      put("id", g.getString("id"))
      put("status", g.getString("status"))
      put("team1_name", t1.getString("name"))
      put("team2_name", t2.getString("name"))
      put("team1_score", t1.getInt("score"))
      put("team2_score", t2.getInt("score"))
      put("timer_seconds", config.getInt("timerSeconds"))
      put("rounds_played", rounds.length())
      put("winner", if (winner.isBlank()) null else winner)
      put("state_json", gameJson)
      put("created_at", g.getString("createdAt"))
      put("updated_at", g.getString("updatedAt"))
      put("finished_at", g.optString("finishedAt", "").ifBlank { null })
    }
    getDb().insertWithOnConflict("games", null, cv, SQLiteDatabase.CONFLICT_REPLACE)
    Unit
  }

  @JavascriptInterface
  fun deleteGame(id: String): Boolean = synchronized(dbLock) {
    getDb().delete("games", "id = ?", arrayOf(id)) > 0
  }

  @JavascriptInterface
  fun minimizeApp() {
    onMinimize?.invoke()
  }

  @JavascriptInterface
  fun vibrateMs(ms: Long) {
    val clamped = ms.coerceIn(10L, 400L)
    try {
      if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
        val vm = context.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager
        vm?.defaultVibrator?.vibrate(
          VibrationEffect.createOneShot(clamped, VibrationEffect.DEFAULT_AMPLITUDE),
        )
      } else {
        @Suppress("DEPRECATION")
        val vib = context.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
          vib?.vibrate(VibrationEffect.createOneShot(clamped, VibrationEffect.DEFAULT_AMPLITUDE))
        } else {
          @Suppress("DEPRECATION")
          vib?.vibrate(clamped)
        }
      }
    } catch (_: Exception) {
      // Ignore haptic hardware errors
    }
  }
}
