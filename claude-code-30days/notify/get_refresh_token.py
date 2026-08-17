#!/usr/bin/env python3
"""카카오 refresh token 을 대화형으로 발급받는다. 최초 1회만 실행하면 된다.

사전 준비 (developers.kakao.com):
  1) 애플리케이션 추가 → REST API 키 확보
  2) 카카오 로그인 활성화 ON
  3) Redirect URI 에 https://localhost:3000/oauth 등록
  4) 동의항목에서 '카카오톡 메시지 전송(talk_message)' 사용 설정

실행:
  python3 get_refresh_token.py
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

AUTH_URL = "https://kauth.kakao.com/oauth/authorize"
TOKEN_URL = "https://kauth.kakao.com/oauth/token"
DEFAULT_REDIRECT = "https://localhost:3000/oauth"


def main() -> None:
    rest_api_key = input("REST API 키: ").strip()
    if not rest_api_key:
        raise SystemExit("REST API 키가 필요합니다.")

    redirect_uri = input(f"Redirect URI [{DEFAULT_REDIRECT}]: ").strip() or DEFAULT_REDIRECT

    query = urllib.parse.urlencode(
        {
            "client_id": rest_api_key,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "talk_message",
        }
    )
    print("\n1) 아래 주소를 브라우저에서 열고 로그인 + 동의하세요:\n")
    print(f"   {AUTH_URL}?{query}\n")
    print("2) 동의 후 브라우저가 이동한 주소는 열리지 않는 페이지일 수 있습니다.")
    print("   주소창의 ?code=XXXXX 부분에서 XXXXX 만 복사하세요.")
    print("   (code 는 몇 분 안에 만료되니 바로 붙여넣으세요)\n")

    code = input("code: ").strip()
    if not code:
        raise SystemExit("code 가 필요합니다.")

    body = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "client_id": rest_api_key,
            "redirect_uri": redirect_uri,
            "code": code,
        }
    ).encode("utf-8")

    req = urllib.request.Request(TOKEN_URL, data=body, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded;charset=utf-8")

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"토큰 발급 실패 {e.code}: {e.read().decode('utf-8', 'replace')}") from e

    refresh = payload.get("refresh_token")
    if not refresh:
        raise SystemExit(f"refresh_token 이 응답에 없습니다: {payload}")

    print("\n=== 발급 완료 ===")
    print("GitHub Secrets 에 아래 두 값을 등록하세요.\n")
    print(f"KAKAO_REST_API_KEY  = {rest_api_key}")
    print(f"KAKAO_REFRESH_TOKEN = {refresh}")
    print(f"\n(refresh token 유효기간: 약 {payload.get('refresh_token_expires_in', 5184000) // 86400}일)")
    print("이 값은 비밀번호와 같습니다. 코드나 채팅에 붙여넣지 마세요.")


if __name__ == "__main__":
    main()
