"""Alerts when a scheduled Taiwan prepare/publish day is missed.

Automatic runs prepare and publish whenever GitHub delivers the slot, including
late crons. A day is missed only after that Taiwan calendar day ends with no
review issue, or with an approved episode still unpublished.
"""
from __future__ import annotations

import os
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from . import config, review
from .safelog import http, log

TAIWAN = ZoneInfo("Asia/Taipei")
LOOKBACK_DAYS = 3
PREPARE_MISS_TITLE = "排程錯過：短片未準備 / Missed prepare day"
PUBLISH_MISS_TITLE = "排程錯過：短片未上片 / Missed publish day"
PREPARE_MISS_TITLES = {
    PREPARE_MISS_TITLE,
    "排程錯過：短片未準備 / Missed prepare window",
}
PUBLISH_MISS_TITLES = {
    PUBLISH_MISS_TITLE,
    "排程錯過：短片未上片 / Missed publish window",
}
PREPARE_FAIL_PREFIX = "今天的短片沒有上"
SKIP_DATES = config.DATA / "skip_dates.txt"
_DAY = re.compile(r"^(\d{4}-\d{2}-\d{2})$")


def taiwan_now(now: datetime | None = None) -> datetime:
    if now is None:
        return datetime.now(TAIWAN)
    if now.tzinfo is None:
        return now.replace(tzinfo=TAIWAN)
    return now.astimezone(TAIWAN)


def taiwan_date(iso_utc: str) -> date:
    stamp = iso_utc.replace("Z", "+00:00")
    return datetime.fromisoformat(stamp).astimezone(TAIWAN).date()


def skip_dates(path=SKIP_DATES) -> set[date]:
    if not path.exists():
        return set()
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.split("#", 1)[0].strip()
        if _DAY.match(text):
            out.add(date.fromisoformat(text))
    return out


def prepare_day_ended(day: date, now: datetime | None = None) -> bool:
    return day < taiwan_now(now).date()


def publish_day_ended(day: date, now: datetime | None = None) -> bool:
    return day < taiwan_now(now).date()


def overdue_approved(approved: list[dict], now: datetime | None = None) -> list[dict]:
    """Approved open reviews whose Taiwan publish day has already ended."""
    t = taiwan_now(now)
    overdue = []
    for item in approved:
        created = item.get("created_at")
        if not created:
            continue
        day = taiwan_date(created)
        if publish_day_ended(day, t):
            overdue.append(item)
    return overdue


def missed_prepare_days(now: datetime | None = None, *, paused: set[date] | None = None,
                        prepared: set[date] | None = None, failed: set[date] | None = None,
                        lookback: int = LOOKBACK_DAYS) -> list[date]:
    """Taiwan dates that ended with no review and no recorded failure."""
    t = taiwan_now(now)
    paused = skip_dates() if paused is None else paused
    prepared = prepared or set()
    failed = failed or set()
    missed = []
    for i in range(lookback + 1):
        day = t.date() - timedelta(days=i)
        if not prepare_day_ended(day, t):
            continue
        if day in paused or day in prepared or day in failed:
            continue
        missed.append(day)
    return missed


def _gh_pages(path: str, params: dict) -> list[dict]:
    items: list[dict] = []
    page = 1
    while page <= 5:
        resp = http("github", "list issues", "GET", f"https://api.github.com/repos/{review.inbox()}/{path}",
                    headers=review._gh(), params={**params, "per_page": 100, "page": page})
        batch = resp.json()
        if not isinstance(batch, list) or not batch:
            break
        items.extend(i for i in batch if "pull_request" not in i)
        if len(batch) < 100:
            break
        page += 1
    return items


def _issue_days(issues: list[dict], pred) -> set[date]:
    days = set()
    for issue in issues:
        if pred(issue) and issue.get("created_at"):
            days.add(taiwan_date(issue["created_at"]))
    return days


def load_watch_state() -> tuple[list[dict], set[date], set[date]]:
    """Open approved reviews, Taiwan dates that already have a review, and prepare-fail dates."""
    approved = review.approved_issues()
    reviews = _gh_pages("issues", {"labels": "review", "state": "all"})
    prepared = _issue_days(reviews, lambda i: review.MARKER.search(i.get("body") or ""))
    others = _gh_pages("issues", {"state": "all"})
    failed = _issue_days(others, lambda i: (i.get("title") or "").startswith(PREPARE_FAIL_PREFIX))
    return approved, prepared, failed


def watch_report(now: datetime | None = None, *, approved: list[dict] | None = None,
                 paused: set[date] | None = None, prepared: set[date] | None = None,
                 failed: set[date] | None = None) -> dict:
    t = taiwan_now(now)
    if approved is None or prepared is None or failed is None:
        loaded_approved, loaded_prepared, loaded_failed = load_watch_state()
        approved = loaded_approved if approved is None else approved
        prepared = loaded_prepared if prepared is None else prepared
        failed = loaded_failed if failed is None else failed
    overdue = overdue_approved(approved, t)
    missed = missed_prepare_days(t, paused=paused, prepared=prepared, failed=failed)
    return {"now": t, "overdue": overdue, "missed_prepare": missed}


def _alert_body(kind: str, report: dict, run_url: str) -> str:
    t = report["now"]
    lines = [
        f"自動排程在台灣時間 {t:%Y-%m-%d %H:%M} 檢查時發現漏做，這次沒有當成成功略過。",
        f"The scheduled run at {t:%Y-%m-%d %H:%M} Taiwan found missed work and did not exit as a quiet success.",
        "",
    ]
    if kind == "publish":
        lines.append("已核准但仍未上片的集數 / Approved episodes still unpublished:")
        for item in report["overdue"]:
            created = item.get("created_at") or "?"
            lines.append(f"- #{item['number']} `{item['tag']}`（審核 issue 開於 {created}）")
        lines += [
            "",
            "自動上片會在 GitHub 送達排程時進行，不限時段。請手動執行 Publish episode（mode=publish），"
            "或等下一個自動時段補上仍保持核准的集數。",
            "Automatic posting runs whenever the scheduled slot arrives. Dispatch Publish episode with "
            "mode=publish, or leave the review open for the next automatic run.",
        ]
    else:
        lines.append("日期結束後仍沒有「今晚上片」審核 issue 的日子 / Days with no review issue after the Taiwan date ended:")
        for day in report["missed_prepare"]:
            lines.append(f"- {day.isoformat()}")
        lines += [
            "",
            "自動準備會在 GitHub 送達排程時進行，不限時段。請手動執行 Publish episode（mode=prepare），"
            "或等下一個自動時段。",
            "Automatic prepare runs whenever the scheduled slot arrives. Dispatch Publish episode with "
            "mode=prepare, or wait for the next automatic slot.",
        ]
    if run_url:
        lines += ["", f"Actions: {run_url}"]
    lines += ["", "處理完把這則關掉即可。Close this when the missed day is handled."]
    return "\n".join(lines)


def _open_alert(titles: set[str]) -> dict | None:
    issues = _gh_pages("issues", {"state": "open"})
    for issue in issues:
        if (issue.get("title") or "") in titles:
            return issue
    return None


def upsert_alert(title: str, body: str, titles: set[str] | None = None) -> None:
    existing = _open_alert(titles or {title})
    if existing:
        http("github", "comment schedule alert", "POST",
             f"https://api.github.com/repos/{review.inbox()}/issues/{existing['number']}/comments",
             headers=review._gh(), json={"body": body})
        log(f"Updated schedule alert #{existing['number']}")
        return
    resp = http("github", "open schedule alert", "POST",
                f"https://api.github.com/repos/{review.inbox()}/issues",
                headers=review._gh(),
                json={"title": title, "body": body, "assignees": [review.owner()]})
    log(f"Opened schedule alert #{resp.json()['number']}")


def close_alerts(kind: str) -> None:
    report = watch_report()
    if kind == "publish" and report["overdue"]:
        log("Publish alert stays open: an approved episode is still unpublished.")
        return
    if kind == "prepare" and report["missed_prepare"]:
        log("Prepare alert stays open: a prepare day is still missed.")
        return
    titles = PUBLISH_MISS_TITLES if kind == "publish" else PREPARE_MISS_TITLES
    existing = _open_alert(titles)
    if not existing:
        return
    http("github", "comment schedule alert", "POST",
         f"https://api.github.com/repos/{review.inbox()}/issues/{existing['number']}/comments",
         headers=review._gh(),
         json={"body": "漏做已補上，關閉這則通知。The missed work is done; closing this alert."})
    http("github", "close schedule alert", "PATCH",
         f"https://api.github.com/repos/{review.inbox()}/issues/{existing['number']}",
         headers=review._gh(), json={"state": "closed", "state_reason": "completed"})
    log(f"Closed schedule alert #{existing['number']}")


def run_watch(alert: bool = False, run_url: str = "", now: datetime | None = None) -> int:
    report = watch_report(now)
    overdue, missed = report["overdue"], report["missed_prepare"]
    if not overdue and not missed:
        log("Schedule watch: no overdue unpublished episode and no missed prepare day.")
        return 0
    if overdue:
        log("Overdue unpublished episode(s): " +
            ", ".join(f"#{i['number']} {i['tag']}" for i in overdue))
    if missed:
        log("Missed prepare day(s): " + ", ".join(d.isoformat() for d in missed))
    if alert:
        url = run_url or os.environ.get("RUN_URL", "")
        if overdue:
            upsert_alert(PUBLISH_MISS_TITLE, _alert_body("publish", report, url), PUBLISH_MISS_TITLES)
        if missed:
            upsert_alert(PREPARE_MISS_TITLE, _alert_body("prepare", report, url), PREPARE_MISS_TITLES)
    print("::error::Scheduled prepare/publish missed work; see the log and alert issue.")
    return 1
