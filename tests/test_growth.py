"""Answer-first scripts (alternating with the classic order) and the shared Threads daily budget."""
import json
from datetime import datetime, timezone

from shorts import config, script as sm, social, stocks, threads_budget


def test_answer_first_has_no_credits_scene_and_both_share_the_length_limit(monkeypatch):
    a, c = sm.system("answer_first"), sm.system("classic")
    assert "2. paper:" in c and "2. paper:" not in a and "Never use the 'paper' visual" in a
    assert "Length rule" in a and "Length rule" in c and "{hook}" not in sm.zh_system("classic")
    monkeypatch.delenv("MAX_SECONDS", raising=False)
    assert sm.budget("answer_first") == sm.budget("classic") == (540, 312)  # 2 minutes
    monkeypatch.setenv("MAX_SECONDS", "60")
    assert sm.budget("classic") == (270, 156)


def test_format_alternates_by_taiwan_day_and_can_be_fixed(monkeypatch):
    monkeypatch.delenv("SCRIPT_FORMAT", raising=False)
    days = {sm.pick_format(datetime(2026, 11, d, 12, tzinfo=timezone.utc)) for d in (25, 26)}
    assert days == {"answer_first", "classic"}
    monkeypatch.setenv("SCRIPT_FORMAT", "classic")
    assert sm.pick_format(datetime(2026, 11, 25, tzinfo=timezone.utc)) == "classic"


def test_script_format_is_read_from_the_scenes():
    assert sm.script_format({"scenes": [{"visual": "hook"}, {"visual": "paper"}]}) == "classic"
    assert sm.script_format({"scenes": [{"visual": "hook"}, {"visual": "funnel"}]}) == "answer_first"


def _write(path, rows):
    path.write_text(json.dumps(rows), encoding="utf-8")


def test_threads_budget_counts_stock_and_free_posts_per_taiwan_day(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA", tmp_path)
    monkeypatch.delenv("THREADS_DAILY_CAP", raising=False)
    now = datetime(2026, 11, 25, 5, tzinfo=timezone.utc)  # 13:00 Taiwan
    assert threads_budget.room(now) == 1
    # 2026-11-24 23:30 UTC is already 11-25 in Taiwan; the instagram post does not count
    _write(tmp_path / "stock_history.json", [{"platform": "threads", "posted": "2026-11-24T23:30:00+00:00"}])
    _write(tmp_path / "social_history.json", [{"platform": "instagram", "posted": "2026-11-25T03:00:00+00:00"}])
    assert threads_budget.extras_today(now) == 1 and threads_budget.room(now) == 0
    monkeypatch.setenv("THREADS_DAILY_CAP", "4")
    assert threads_budget.room(now) == 2


def test_stock_slot_is_skipped_before_any_claude_call_when_threads_is_full(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA", tmp_path)
    monkeypatch.setattr(stocks, "HISTORY", tmp_path / "stock_history.json")
    _write(tmp_path / "social_history.json", [{"platform": "threads", "posted": datetime.now(timezone.utc).isoformat()}])
    monkeypatch.setattr(stocks, "discover", lambda *a, **k: (_ for _ in ()).throw(AssertionError("called")))
    assert stocks.make("noon") is None


def test_free_posts_respect_the_shared_budget_and_languages(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA", tmp_path)
    monkeypatch.delenv("PUBLISH_LANGS", raising=False)
    now = datetime(2026, 11, 25, 3, tzinfo=timezone.utc)
    assert social.room([], now)["threads"] == 1
    _write(tmp_path / "stock_history.json", [{"platform": "threads", "posted": "2026-11-25T00:05:00+00:00"}])
    assert social.room([], now)["threads"] == 0
    monkeypatch.setenv("PUBLISH_LANGS", "zh")  # the owner's override: Chinese only everywhere
    assert social.langs("threads") == social.langs("instagram") == {"zh"}
    post = social.Post(platform="threads", lang="en", kind="follow_up", text="hi", episodes=["e"], why="w",
                       news_index=-1, slides=[])
    zh = post.model_copy(update={"lang": "zh"})
    kept = social.validate(social.Plan(posts=[post, zh]), {"e": {}}, {"threads": 2, "instagram": 0}, 0).posts
    assert [p.lang for p in kept] == ["zh"]


def test_publish_langs_repo_variable_parses(monkeypatch):
    from shorts import engage, pipeline
    monkeypatch.delenv("PUBLISH_LANGS", raising=False)
    assert config.publish_langs() == ("zh",)
    monkeypatch.setenv("PUBLISH_LANGS", "zh en")
    assert config.publish_langs() == ("zh", "en")
    assert pipeline.langs() == ("zh", "en") and engage.langs() == ("zh", "en")
    monkeypatch.setenv("PUBLISH_LANGS", "zh,en,xx")
    assert config.publish_langs() == ("zh", "en")
    monkeypatch.setenv("PUBLISH_LANGS", "")
    assert config.publish_langs() == ("zh",)


def test_both_formats_start_from_the_viewers_question_and_a_zero_context_hook():
    for fmt in sm.FORMATS:
        text = sm.system(fmt)
        assert "core_question_zh" in text and "Zero-context test" in text and "At most 4 numbers" in text
        assert "heart of the channel" not in text  # the method serves the question (method_depth=deep says otherwise)
        z = sm.zh_system(fmt)
        assert "Zero-context test" in z and "core_question_zh" in z
    # old episodes load without the new fields
    old = sm.Script.model_validate({k: v for k, v in _script().model_dump().items()
                                    if k not in ("core_question_zh", "answer_zh")})
    assert old.core_question_zh == ""


def _script(lines=("看不懂的開場", "第二句")):
    scene = lambda v: sm.Scene(visual=v, heading_zh="h", heading_en="H", labels=[], labels_en=[], values=[],
                               big_text="", big_text_en="", lines=[sm.Line(zh=l, en="x") for l in lines])
    return sm.Script(core_question_zh="定了目標會偷挑薄書嗎？", answer_zh="會，年底特別明顯", title_zh="t",
                     title_en="t", paper_title_zh="t", scenes=[scene(v) for v in ("hook", "funnel", "bars", "spotlight",
                     "takeaway")], description_zh="d", description_en="d", hashtags=["a"],
                     method_summary="m", limitations="l")


def test_clarity_check_reads_only_the_chinese_video_and_revises_once_when_unclear(monkeypatch):
    seen, revised = [], []

    def ask(schema, system, content, **k):
        seen.append(content)
        return sm.Clarity(hook_problem="unknown name Goodreads", question="", answer="",
                          confusing=["「比對照組少7分」 7 points of what"], off_track=[])

    monkeypatch.setattr(sm.llm, "ask", ask)
    monkeypatch.setattr(sm, "revise", lambda paper, s, fb: (revised.append(fb), (s, ""))[1])
    sm.clarity_pass(object(), _script())
    assert len(seen) == 1 and "看不懂的開場" in seen[0] and "Abstract" not in seen[0]  # no paper: a viewer's view
    assert len(revised) == 1 and "zero-context" in revised[0] and "7 points" in revised[0]
    assert "定了目標會偷挑薄書嗎" in revised[0]  # the viewer missed the question, so the writer is reminded of it


def test_clear_video_or_failed_check_is_left_alone(monkeypatch):
    revised = []
    monkeypatch.setattr(sm, "revise", lambda *a: revised.append(1))
    monkeypatch.setattr(sm.llm, "ask", lambda *a, **k: sm.Clarity(hook_problem="", question="q", answer="a",
                                                                  confusing=[], off_track=[]))
    sm.clarity_pass(object(), _script())

    def boom(*a, **k):
        raise RuntimeError("down")

    monkeypatch.setattr(sm.llm, "ask", boom)
    sm.clarity_pass(object(), _script())
    assert revised == []
