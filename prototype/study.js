/* 今日学习原型。词库选择、7 词一组、答对 3 次后当天不再出现。只存在浏览器里。 */
var Study = (function () {
  var RECORDS = "eg.studyRecords";
  var RUN = "eg.studyRun";

  function read(key, fallback) {
    try {
      var raw = localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (e) {
      return fallback;
    }
  }
  function write(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  }
  function today() {
    var date = new Date();
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    return date.getFullYear() + "-" + pad(date.getMonth() + 1) + "-" + pad(date.getDate());
  }
  function pool(examId) {
    var bookIds = DB.books.filter(function (book) { return book.exam === examId; }).map(function (book) { return book.id; });
    return DB.words.filter(function (word) {
      return word.books.some(function (id) { return bookIds.indexOf(id) !== -1; });
    });
  }
  function records() { return read(RECORDS, {}); }
  function recordOf(examId, id) {
    var book = records()[examId];
    return (book && book[String(id)]) || null;
  }
  function saveRecord(examId, id, patch) {
    var all = records();
    var book = all[examId] || {};
    book[String(id)] = Object.assign({ reps: 0, status: "learning", day: "", lastResult: "" }, book[String(id)] || {}, patch);
    all[examId] = book;
    write(RECORDS, all);
  }
  function profileLocal() {
    try {
      var raw = localStorage.getItem("eg.profileLocal");
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  }
  function goalExam() {
    var saved = profileLocal();
    if (saved && saved.exam) return saved.exam;
    return (window.DB && DB.user && DB.user.exam) || "cet6";
  }
  function profileDefault() {
    var saved = profileLocal();
    var fromSaved = saved ? parseInt(saved.dailyNew, 10) : 0;
    if (fromSaved >= 7) return fromSaved;
    var fromUser = window.DB && DB.user ? parseInt(DB.user.dailyNew, 10) : 0;
    return fromUser >= 7 ? fromUser : 7;
  }
  function quota() {
    return profileDefault();
  }
  function wordById(id) {
    for (var i = 0; i < DB.words.length; i++) if (DB.words[i].id === Number(id)) return DB.words[i];
    return null;
  }
  function shuffle(list) {
    var copy = list.slice();
    for (var i = copy.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = copy[i];
      copy[i] = copy[j];
      copy[j] = tmp;
    }
    return copy;
  }
  function markedToday(examId) {
    return pool(examId).filter(function (word) {
      var record = recordOf(examId, word.id);
      return record && record.status === "today";
    }).length;
  }
  function learnedToday(examId) {
    return pool(examId).filter(function (word) {
      var record = recordOf(examId, word.id);
      return record && record.status === "today" && record.day === today();
    }).length;
  }
  function remainingNew(examId) {
    return Math.max(0, quota(examId) - learnedToday(examId));
  }
  function availableNew(examId) {
    return Math.min(remainingNew(examId), unusedNewIds(examId).length);
  }
  function unusedNewIds(examId) {
    var ids = pool(examId).filter(function (word) {
      var record = recordOf(examId, word.id);
      return !record || (record.status !== "today" && record.status !== "mastered");
    }).map(function (word) { return word.id; });
    return byPriority(examId, ids);
  }
  function reviewIds(examId) {
    var ids = pool(examId).filter(function (word) {
      var record = recordOf(examId, word.id);
      return record && record.status === "today" && record.day && record.day < today();
    }).map(function (word) { return word.id; });
    return byPriority(examId, ids);
  }
  function isPriority(examId, id) {
    var record = recordOf(examId, id);
    return !!(record && record.priority && record.status !== "mastered");
  }
  function byPriority(examId, ids) {
    var hot = [];
    var rest = [];
    ids.forEach(function (id) { (isPriority(examId, id) ? hot : rest).push(id); });
    return shuffle(hot).concat(shuffle(rest));
  }
  function yesterday() {
    var parts = today().split("-");
    var date = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    date.setDate(date.getDate() - 1);
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    return date.getFullYear() + "-" + pad(date.getMonth() + 1) + "-" + pad(date.getDate());
  }
  function readingWords(examId) {
    return pool(examId).filter(function (word) {
      var record = recordOf(examId, word.id);
      if (!record) return false;
      var listed = (window.DB.passages || []).some(function (passage) {
        return passage.words.indexOf(word.head) !== -1;
      });
      if (!listed) return false;
      if (record.priority || record.lastResult === "wrong" || record.lastResult === "fuzzy") return true;
      if (record.day === today() || record.readingDay === today() || record.status === "today") return true;
      return false;
    });
  }
  function passagesFor(words) {
    var heads = words.map(function (word) { return word.head; });
    return (window.DB.passages || []).map(function (passage, index) {
      var matched = passage.words.filter(function (head) { return heads.indexOf(head) !== -1; });
      if (!matched.length) return null;
      return {
        index: index,
        show: passage.show,
        title: passage.title,
        text: passage.text,
        words: passage.words,
        matched: matched,
      };
    }).filter(Boolean);
  }
  function priorityWords(examId) {
    return pool(examId).filter(function (word) {
      return isPriority(examId, word.id);
    });
  }
  function recordReading(examId, word, correct) {
    var record = recordOf(examId, word.id) || {};
    var patch = {
      reading: correct ? "ok" : "wrong",
      readingDay: today(),
      priority: correct ? !!record.priority : true,
    };
    if (!correct && record.status === "mastered") {
      patch.status = "today";
      patch.day = yesterday();
      patch.reps = 0;
      patch.lastResult = "wrong";
      patch.priority = true;
    } else if (!correct) {
      patch.lastResult = record.lastResult === "wrong" ? "wrong" : "fuzzy";
    }
    saveRecord(examId, word.id, patch);
    return recordOf(examId, word.id);
  }
  function chain(examId) {
    var waiting = reviewIds(examId).length;
    var reviewBusy = hasRun(examId, "review") || waiting > 0;
    var learnBusy = hasRun(examId, "new") || availableNew(examId) > 0;
    var words = readingWords(examId);
    var passages = passagesFor(words);
    var pendingRead = words.filter(function (word) {
      var record = recordOf(examId, word.id);
      return !record || record.readingDay !== today();
    });
    var readBusy = !reviewBusy && !learnBusy && passages.length > 0 && pendingRead.length > 0;
    var next = reviewBusy ? "review" : learnBusy ? "new" : readBusy ? "read" : "done";
    var learned = progress(examId);
    return {
      next: next,
      waiting: waiting,
      remain: availableNew(examId),
      reviewBusy: reviewBusy,
      learnBusy: learnBusy,
      readBusy: readBusy,
      passages: passages,
      readingWords: words,
      pendingRead: pendingRead,
      priority: priorityWords(examId),
      mastered: learned.mastered,
      total: learned.total,
    };
  }
  function progress(examId) {
    var words = pool(examId);
    var mastered = words.filter(function (word) {
      var record = recordOf(examId, word.id);
      return record && record.status === "mastered";
    }).length;
    var waiting = reviewIds(examId).length;
    return { mastered: mastered, total: words.length, waiting: waiting };
  }
  function refill(run) {
    var active = (run.active || []).filter(function (id) { return (run.reps[id] || 0) < 3; });
    if (run.mode === "review") {
      run.pool.forEach(function (id) {
        if (active.length >= 7) return;
        if (active.indexOf(id) === -1 && (run.reps[id] || 0) < 3) active.push(id);
      });
    } else {
      while (active.length < 7 && run.introduced.length < run.target) {
        var next = run.pool.find(function (id) { return run.introduced.indexOf(id) === -1; });
        if (next == null) break;
        run.introduced.push(next);
        active.push(next);
        run.reps[next] = 0;
      }
    }
    run.active = active;
    run.tasks = active.map(function (id) {
      var kind = run.mode === "new" && !(run.reps[id] > 0) ? "learn" : "choice";
      return { id: id, kind: kind };
    });
    run.cursor = 0;
    run.phase = "choice";
  }
  function topUp(run) {
    if (run.mode === "review") {
      run.pool.forEach(function (id) {
        if (run.active.length >= 7) return;
        if (run.active.indexOf(id) === -1 && (run.reps[id] || 0) < 3) {
          run.active.push(id);
          run.tasks.push({ id: id, kind: "choice" });
        }
      });
      return;
    }
    while (run.active.length < 7 && run.introduced.length < run.target) {
      var next = run.pool.find(function (id) { return run.introduced.indexOf(id) === -1; });
      if (next == null) break;
      run.introduced.push(next);
      run.active.push(next);
      run.reps[next] = 0;
      run.tasks.push({ id: next, kind: "learn" });
    }
  }
  function syncTask(run) {
    var task = run.tasks[run.cursor];
    run.phase = task ? task.kind : "choice";
  }
  function deferImmediate(run, id) {
    var task = run.tasks[run.cursor];
    if (!task || Number(task.id) !== Number(id) || task.kind === "learn") return;
    if (run.tasks.length < 2) return;
    run.tasks.push(run.tasks.splice(run.cursor, 1)[0]);
    if (run.cursor >= run.tasks.length) run.cursor = 0;
  }
  function deferSameWordSpell(run, id) {
    var task = run.tasks[run.cursor];
    if (!task || task.kind !== "spell" || Number(task.id) !== Number(id)) return;
    if (run.tasks.length > 1) {
      run.tasks.push(run.tasks.splice(run.cursor, 1)[0]);
      if (run.cursor >= run.tasks.length) run.cursor = 0;
      task = run.tasks[run.cursor];
      if (!task || task.kind !== "spell" || Number(task.id) !== Number(id)) return;
    }
    var other = null;
    run.active.some(function (item) {
      if (Number(item) !== Number(id) && (run.reps[item] || 0) < 3) { other = item; return true; }
      return false;
    });
    if (other != null) run.tasks.splice(run.cursor, 0, { id: other, kind: "choice" });
  }
  function freshRun(examId, mode) {
    var ids = mode === "review" ? shuffle(reviewIds(examId)) : unusedNewIds(examId);
    var run = {
      exam: examId,
      mode: mode,
      date: today(),
      target: mode === "review" ? ids.length : Math.min(remainingNew(examId), ids.length),
      pool: ids,
      introduced: [],
      active: [],
      reps: {},
      cursor: 0,
      phase: "choice",
      taught: {},
    };
    if (mode === "review") {
      run.introduced = ids.slice();
      ids.forEach(function (id) { run.reps[id] = 0; });
    }
    refill(run);
    persist(run);
    return run;
  }
  function readRuns() {
    var raw = read(RUN, {});
    if (!raw || raw.exam) return {};
    return raw;
  }
  function loadRun(examId, mode) {
    var run = readRuns()[examId + ":" + mode];
    if (run && run.date === today() && run.active && run.active.length) {
      if (!run.tasks || !run.tasks.length) {
        run.tasks = run.active.map(function (id) {
          var kind = run.mode === "new" && !(run.reps[id] > 0) ? "learn" : "choice";
          return { id: id, kind: kind };
        });
        run.cursor = 0;
      }
      if (run.mode === "new" && !run.taught) {
        run.taught = {};
        run.tasks = run.active.filter(function (id) { return (run.reps[id] || 0) < 3; }).map(function (id) {
          return { id: id, kind: "learn" };
        });
        run.cursor = 0;
      }
      syncTask(run);
      persist(run);
      return run;
    }
    return freshRun(examId, mode);
  }
  function hasRun(examId, mode) {
    var run = readRuns()[examId + ":" + mode];
    return !!(run && run.date === today() && run.active && run.active.length);
  }
  function persist(run) {
    var all = readRuns();
    all[run.exam + ":" + run.mode] = run;
    write(RUN, all);
  }
  function currentTask(run) {
    if (!run || !run.tasks || !run.tasks.length) return null;
    return run.tasks[run.cursor] || run.tasks[0];
  }
  function currentWord(run) {
    var task = currentTask(run);
    if (!task) return null;
    return wordById(task.id);
  }
  function choicesFor(word, examId) {
    var sameBook = pool(examId).filter(function (item) { return item.id !== word.id; });
    var samePos = sameBook.filter(function (item) { return item.pos === word.pos; });
    var source = samePos.length >= 3 ? samePos : sameBook;
    var wrong = shuffle(source.filter(function (item) { return item.meaning !== word.meaning; })).slice(0, 3);
    while (wrong.length < 3) wrong.push(DB.words[wrong.length % DB.words.length]);
    return shuffle(wrong.map(function (item) { return item.meaning; }).concat([word.meaning]));
  }
  function finishWord(run, id) {
    var doneStatus = run.mode === "review" ? "mastered" : "today";
    saveRecord(run.exam, id, { status: doneStatus, reps: 3, day: today(), lastResult: "ok", priority: false });
    run.active = run.active.filter(function (item) { return item !== id; });
    run.tasks = (run.tasks || []).filter(function (task) { return Number(task.id) !== Number(id); });
    if (run.cursor >= run.tasks.length) run.cursor = 0;
  }
  function settle(run, id) {
    if (!run.tasks.length) {
      var unfinished = run.active.filter(function (item) { return (run.reps[item] || 0) < 3; });
      if (!unfinished.length) {
        var pending = run.mode === "review"
          ? run.pool.some(function (item) { return (run.reps[item] || 0) < 3; })
          : run.introduced.length < run.target;
        if (!pending) return true;
        refill(run);
        return !run.tasks.length;
      }
      run.tasks = unfinished.map(function (item) {
        var kind = run.mode === "new" && !(run.reps[item] > 0) ? "learn" : "choice";
        return { id: item, kind: kind };
      });
      run.cursor = 0;
    }
    syncTask(run);
    return false;
  }
  function answer(run, correct) {
    var task = currentTask(run);
    if (!task) return { done: true };
    var id = task.id;
    run.tasks.splice(run.cursor, 1);
    if (run.cursor >= run.tasks.length) run.cursor = 0;
    if (task.kind === "learn") {
      run.taught = run.taught || {};
      run.taught[id] = true;
      run.tasks.push({ id: id, kind: "choice" });
      deferImmediate(run, id);
    } else if (task.kind === "choice") {
      if (!correct) {
        saveRecord(run.exam, id, { lastResult: "wrong", priority: true, status: (recordOf(run.exam, id) && recordOf(run.exam, id).status) || "learning" });
        run.tasks.push({ id: id, kind: "choice" });
      } else {
        run.tasks.push({ id: id, kind: "spell" });
        topUp(run);
        deferSameWordSpell(run, id);
      }
    } else if (!correct) {
      saveRecord(run.exam, id, { lastResult: "fuzzy", priority: true, status: (recordOf(run.exam, id) && recordOf(run.exam, id).status) || "learning" });
      run.tasks.push({ id: id, kind: "choice" });
    } else {
      run.reps[id] = (run.reps[id] || 0) + 1;
      if (run.reps[id] >= 3) {
        finishWord(run, id);
        topUp(run);
      } else {
        run.tasks.push({ id: id, kind: "choice" });
      }
    }
    if (run.cursor >= run.tasks.length) run.cursor = 0;
    var done = settle(run, id);
    persist(run);
    return { done: done, word: wordById(id), reps: run.reps[id] || 0 };
  }
  function fileMiss(word, status) {
    if (!word || (status !== "wrong" && status !== "fuzzy")) return false;
    var kept = { speak: 1, write: 1, read: 1 };
    var map = read("eg.wordStatus", {});
    var cache = read("eg.wordCache", {});
    var snap = cache[String(word.id)];
    var init = window.DB.statusInit || {};
    var current = (snap && snap.status) || map[String(word.id)] || init[word.id] || "learning";
    if (kept[current]) return false;
    map[String(word.id)] = status;
    write("eg.wordStatus", map);
    cache[String(word.id)] = {
      id: word.id,
      head: word.head,
      phonetic: word.phonetic || "",
      pos: word.pos || "",
      meaning: word.meaning || "",
      example: word.example || "",
      books: word.books || [],
      reviews: (snap && snap.reviews) || [],
      status: status,
    };
    write("eg.wordCache", cache);
    return true;
  }
  function weakWords() {
    var all = records();
    var found = {};
    Object.keys(all).forEach(function (examId) {
      var book = all[examId];
      if (!book || typeof book !== "object") return;
      Object.keys(book).forEach(function (id) {
        var record = book[id];
        if (!record || record.status === "mastered") return;
        if (record.lastResult !== "wrong" && record.lastResult !== "fuzzy") return;
        var word = wordById(id);
        if (!word || found[word.head]) return;
        found[word.head] = {
          head: word.head,
          meaning: word.meaning,
          reason: record.lastResult === "fuzzy" ? "模糊" : "记错",
        };
      });
    });
    return Object.keys(found).map(function (head) { return found[head]; });
  }

  return {
    goalExam: goalExam,
    profileDefault: profileDefault,
    fileMiss: fileMiss,
    today: today,
    pool: pool,
    quota: quota,
    markedToday: markedToday,
    learnedToday: learnedToday,
    remainingNew: remainingNew,
    availableNew: availableNew,
    hasRun: hasRun,
    progress: progress,
    reviewIds: reviewIds,
    readingWords: readingWords,
    passagesFor: passagesFor,
    priorityWords: priorityWords,
    recordReading: recordReading,
    chain: chain,
    loadRun: loadRun,
    currentWord: currentWord,
    currentTask: currentTask,
    choicesFor: choicesFor,
    answer: answer,
    weakWords: weakWords,
    wordById: wordById,
  };
})();
