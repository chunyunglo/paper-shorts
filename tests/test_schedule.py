"""Missed-day detection for scheduled prepare/publish runs."""
from datetime import date, datetime
from zoneinfo import ZoneInfo

from shorts import schedule

TW = ZoneInfo("Asia/Taipei")


def at(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp).replace(tzinfo=TW)


def review_item(number: int, created_utc: str, tag: str = "ep-20261226-demo") -> dict:
    return {"number": number, "tag": tag, "created_at": created_utc, "title": "[今晚上片] demo"}


def test_todays_approved_episode_is_not_overdue_on_the_same_taiwan_day():
    approved = [review_item(180, "2026-12-26T06:10:33Z")]  # 14:10 Taiwan
    assert schedule.overdue_approved(approved, at("2026-12-26 14:30")) == []
    assert schedule.overdue_approved(approved, at("2026-12-26 19:00")) == []
    assert schedule.overdue_approved(approved, at("2026-12-26 23:30")) == []
    assert schedule.overdue_approved(approved, at("2026-12-26 23:45")) == []


def test_approved_episode_is_overdue_after_the_taiwan_day_ends():
    approved = [review_item(180, "2026-12-26T06:10:33Z")]
    overnight = schedule.overdue_approved(approved, at("2026-12-27 00:45"))
    afternoon = schedule.overdue_approved(approved, at("2026-12-27 14:10"))
    assert [i["number"] for i in overnight] == [180]
    assert [i["number"] for i in afternoon] == [180]


def test_todays_waiting_review_is_not_overdue_when_yesterday_is():
    approved = [
        review_item(180, "2026-12-26T06:10:33Z", "ep-20261226-old"),
        review_item(182, "2026-12-27T06:05:00Z", "ep-20261227-new"),
    ]
    overdue = schedule.overdue_approved(approved, at("2026-12-27 14:10"))
    assert [i["number"] for i in overdue] == [180]


def test_remake_created_today_waits_until_the_taiwan_day_ends():
    approved = [review_item(190, "2026-12-28T06:20:00Z", "ep-20261220-old-r1420")]
    assert schedule.overdue_approved(approved, at("2026-12-28 15:00")) == []
    assert schedule.overdue_approved(approved, at("2026-12-28 23:45")) == []
    assert [i["number"] for i in schedule.overdue_approved(approved, at("2026-12-29 00:10"))] == [190]


def test_missed_prepare_ignores_skip_days_success_and_already_failed_days():
    now = at("2026-12-28 01:15")
    missed = schedule.missed_prepare_days(
        now,
        paused={date(2026, 12, 25)},
        prepared={date(2026, 12, 26)},
        failed={date(2026, 12, 24)},
    )
    assert missed == [date(2026, 12, 27)]


def test_same_day_late_run_does_not_flag_today_as_missed():
    missed = schedule.missed_prepare_days(
        at("2026-12-27 20:52"),
        paused=set(),
        prepared={date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 26)},
        failed=set(),
    )
    assert missed == []


def test_overnight_run_flags_yesterday_prepare_miss_not_today():
    missed = schedule.missed_prepare_days(
        at("2026-12-28 01:15"),
        paused=set(),
        prepared={date(2026, 12, 25), date(2026, 12, 26)},
        failed=set(),
    )
    assert date(2026, 12, 28) not in missed
    assert date(2026, 12, 27) in missed
    assert date(2026, 12, 26) not in missed


def test_afternoon_prepare_does_not_flag_today_as_missed():
    missed = schedule.missed_prepare_days(
        at("2026-12-28 14:02"),
        paused=set(),
        prepared={date(2026, 12, 25), date(2026, 12, 26), date(2026, 12, 27)},
        failed=set(),
    )
    assert missed == []


def test_skip_dates_file_ignores_comments_and_blanks(tmp_path):
    path = tmp_path / "skip_dates.txt"
    path.write_text("# pause\n2026-10-25\n\n2026-11-05  # owner skip\n", encoding="utf-8")
    assert schedule.skip_dates(path) == {date(2026, 10, 25), date(2026, 11, 5)}


def test_watch_report_is_quiet_on_a_normal_waiting_afternoon():
    report = schedule.watch_report(
        at("2026-12-26 16:00"),
        approved=[review_item(180, "2026-12-26T06:10:33Z")],
        paused=set(),
        prepared={date(2026, 12, 23), date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 26)},
        failed=set(),
    )
    assert report["overdue"] == []
    assert report["missed_prepare"] == []


def test_watch_report_is_quiet_late_on_the_same_taiwan_day():
    report = schedule.watch_report(
        at("2026-12-26 23:45"),
        approved=[review_item(180, "2026-12-26T06:10:33Z")],
        paused=set(),
        prepared={date(2026, 12, 23), date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 26)},
        failed=set(),
    )
    assert report["overdue"] == []
    assert report["missed_prepare"] == []
