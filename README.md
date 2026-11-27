# ibtalk 자동 업로드

`posts/<날짜>/` 폴더가 그 날짜 저녁 8시(한국 시간)에 인스타그램 캐러셀로 올라갑니다.

```
posts/2026-11-28/01.jpg …   카드 (JPG, 순서대로)
posts/2026-11-28/caption.txt 인스타 글
posts/2026-11-28/.posted     올라간 뒤 자동으로 생김 (두 번 올라가지 않게)
```

- 이 저장소에 들어 있는 게시물은 **승인된 것**으로 보고 올라갑니다. 올리기 싫은 날은 그 폴더를 지우세요.
- 폴더를 추가하면 GitHub가 바로 검사합니다 (그림 2~20장, 글 2,200자, 해시태그 30개).
- 실패하면 GitHub가 이메일로 알려 줍니다.
- 이 저장소는 공개라서, 올라가기 전 게시물도 주소를 아는 사람은 볼 수 있습니다.

## 처음 한 번 설정

1. 인스타 계정을 프로페셔널(크리에이터)로 전환합니다.
2. developers.facebook.com → **내 앱** → **앱 만들기** → 사용 사례 **Instagram에서 메시지 및 콘텐츠 관리** → 앱 이름 `ibtalk autopost` → **앱 만들기**.
3. 앱 대시보드 → **사용 사례** → Instagram 항목의 **사용자 지정** → **Instagram 로그인을 통한 API 설정**.
4. **권한**에서 `instagram_business_basic`, `instagram_business_content_publish`가 켜져 있는지 확인합니다.
5. **앱 역할** → **역할** → **Instagram 테스터 추가** → ibtalk 아이디 입력. 그다음 인스타 앱 → 설정 → **앱 및 웹사이트** → **테스터 초대**에서 수락합니다.
6. 3번 화면의 **액세스 토큰 생성** → **계정 추가** → ibtalk로 로그인·허용 → 나온 토큰을 복사합니다.
7. 이 저장소 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret** → 이름 `IG_TOKEN`, 값에 6번 토큰을 붙여 넣고 저장.
8. github.com/settings/personal-access-tokens → **Generate new token** (Fine-grained) → Repository access: 이 저장소만 → Permissions: **Secrets: Read and write** → 생성 후 복사 → 7번과 같은 곳에 `GH_PAT`로 저장. (토큰을 매주 자동 연장하는 데 씁니다.)
9. **Actions** → **Refresh Instagram token** → **Run workflow**. 초록색이면 토큰이 맞습니다.

메뉴 이름은 Meta가 자주 바꿉니다. 안 보이면 그 화면을 캡처해서 Claude에게 보여 주세요.

## 손으로 해 보기

- 검사만: `python3 post.py --date 2026-11-28 --check`
- 지금 바로 올리기: Actions → **Post to Instagram** → Run workflow → 날짜 입력 (실제로 올라갑니다)
- 테스트: `python3 test_post.py`
