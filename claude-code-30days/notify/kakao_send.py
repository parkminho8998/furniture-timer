#!/usr/bin/env python3
"""오늘의 Claude Code 학습 주제를 카카오톡 '나에게 보내기'로 발송한다.

필요한 환경변수:
  KAKAO_REST_API_KEY   Kakao Developers 앱의 REST API 키
  KAKAO_REFRESH_TOKEN  get_refresh_token.py 로 발급받은 refresh token

선택 환경변수:
  PLAN_START_DATE      커리큘럼 Day 1 날짜 (YYYY-MM-DD). 없으면 오늘을 Day 1로 본다.
  PLAN_WEEKDAYS_ONLY   "true"(기본)면 주말은 진도에서 제외한다.
  PLAN_REPO            링크에 쓸 owner/repo. 기본 parkminho8998/furniture-timer
  PLAN_BRANCH          링크에 쓸 브랜치. 기본 main
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN_URL = "https://kauth.kakao.com/oauth/token"
MEMO_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/send"

DAYS_DIR = Path(__file__).resolve().parent.parent / "days"
TOTAL_DAYS = 30
KST = dt.timezone(dt.timedelta(hours=9))

# 카카오 텍스트 템플릿의 text 필드 상한
TEXT_LIMIT = 200


def env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "y", "on")


def weekdays_between(start: dt.date, end: dt.date) -> int:
    """start 부터 end 까지(양끝 포함) 평일 수를 센다. end < start 면 0."""
    if end < start:
        return 0
    total = 0
    full_weeks, remainder = divmod((end - start).days + 1, 7)
    total += full_weeks * 5
    for i in range(remainder):
        if (start + dt.timedelta(days=full_weeks * 7 + i)).weekday() < 5:
            total += 1
    return total


def resolve_day(today: dt.date) -> int | None:
    """오늘이 커리큘럼 몇 일차인지 계산한다. 진행 대상이 아니면 None."""
    raw_start = os.environ.get("PLAN_START_DATE", "").strip()
    if raw_start:
        try:
            start = dt.date.fromisoformat(raw_start)
        except ValueError:
            print(f"PLAN_START_DATE 형식이 잘못됨: {raw_start!r} (YYYY-MM-DD 이어야 함)", file=sys.stderr)
            return None
    else:
        start = today

    if today < start:
        return None

    if env_bool("PLAN_WEEKDAYS_ONLY", True):
        if today.weekday() >= 5:  # 토/일은 쉬는 날
            return None
        day = weekdays_between(start, today)
    else:
        day = (today - start).days + 1

    if day < 1 or day > TOTAL_DAYS:
        return None
    return day


def parse_lesson(day: int) -> tuple[str, list[str]]:
    """day 문서에서 제목과 '오늘의 목표' 불릿을 뽑는다."""
    path = DAYS_DIR / f"day{day:02d}.md"
    if not path.exists():
        raise SystemExit(f"강의 파일이 없습니다: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()

    title = f"Day {day}"
    for line in lines:
        if line.startswith("# "):
            title = line[2:].strip()
            break

    goals: list[str] = []
    in_goals = False
    for line in lines:
        if re.match(r"^##\s", line):
            if in_goals:
                break
            in_goals = "오늘의 목표" in line
            continue
        if in_goals:
            m = re.match(r"^\s*[-*]\s+(.*)", line)
            if m:
                goals.append(re.sub(r"[`*_]", "", m.group(1)).strip())

    return title, goals


def build_message(day: int, title: str, goals: list[str], url: str) -> str:
    header = f"[Claude Code 30일] {title}"
    body_lines = [header, ""]
    for g in goals:
        candidate = body_lines + [f"· {g}"]
        if len("\n".join(candidate)) > TEXT_LIMIT - 20:
            break
        body_lines.append(f"· {g}")
    body_lines += ["", f"오늘 {day}/{TOTAL_DAYS} · 60분"]

    text = "\n".join(body_lines)
    if len(text) > TEXT_LIMIT:
        text = text[: TEXT_LIMIT - 1] + "…"
    return text


def lesson_url(day: int) -> str:
    repo = os.environ.get("PLAN_REPO", "parkminho8998/furniture-timer").strip("/")
    branch = os.environ.get("PLAN_BRANCH", "main").strip()
    return (
        f"https://github.com/{repo}/blob/{urllib.parse.quote(branch)}"
        f"/claude-code-30days/days/day{day:02d}.md"
    )


def post_form(url: str, data: dict[str, str], headers: dict[str, str] | None = None) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded;charset=utf-8")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise SystemExit(f"카카오 API 오류 {e.code}: {detail}") from e


def refresh_access_token(rest_api_key: str, refresh_token: str) -> str:
    payload = post_form(
        TOKEN_URL,
        {
            "grant_type": "refresh_token",
            "client_id": rest_api_key,
            "refresh_token": refresh_token,
        },
    )
    token = payload.get("access_token")
    if not token:
        raise SystemExit(f"access_token 을 받지 못했습니다: {payload}")
    if payload.get("refresh_token"):
        print(
            "::notice::카카오가 새 refresh token 을 발급했습니다. "
            "GitHub Secret KAKAO_REFRESH_TOKEN 을 아래 값으로 갱신하세요.\n"
            f"{payload['refresh_token']}"
        )
    return token


def send_memo(access_token: str, text: str, url: str) -> None:
    template = {
        "object_type": "text",
        "text": text,
        "link": {"web_url": url, "mobile_web_url": url},
        "button_title": "강의 열기",
    }
    result = post_form(
        MEMO_URL,
        {"template_object": json.dumps(template, ensure_ascii=False)},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    if result.get("result_code") not in (0, None):
        raise SystemExit(f"발송 실패: {result}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--day", type=int, help="특정 일차를 강제로 발송 (1-30)")
    ap.add_argument("--dry-run", action="store_true", help="발송하지 않고 본문만 출력")
    args = ap.parse_args()

    if args.day is not None:
        if not 1 <= args.day <= TOTAL_DAYS:
            raise SystemExit(f"--day 는 1..{TOTAL_DAYS} 범위여야 합니다.")
        day = args.day
    else:
        day = resolve_day(dt.datetime.now(KST).date())
        if day is None:
            print("오늘은 커리큘럼 진행일이 아닙니다. 발송을 건너뜁니다.")
            return 0

    title, goals = parse_lesson(day)
    url = lesson_url(day)
    text = build_message(day, title, goals, url)

    print(f"--- Day {day} ---\n{text}\n{url}")

    if args.dry_run:
        return 0

    rest_api_key = os.environ.get("KAKAO_REST_API_KEY", "").strip()
    refresh_token = os.environ.get("KAKAO_REFRESH_TOKEN", "").strip()
    if not rest_api_key or not refresh_token:
        raise SystemExit("KAKAO_REST_API_KEY / KAKAO_REFRESH_TOKEN 환경변수가 필요합니다.")

    access_token = refresh_access_token(rest_api_key, refresh_token)
    send_memo(access_token, text, url)
    print("카카오톡 발송 완료")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
