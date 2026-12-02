# UR5e 원본

- 출처: MuJoCo Menagerie `universal_robots_ur5e` (BSD-3-Clause, `LICENSE` 참고)
- 저장소: https://github.com/google-deepmind/mujoco_menagerie
- 원본 커밋: `79a68d43c43bf2a2b281495be4c0fe7759506db2`
- 복사한 것: `ur5e.xml`, `assets/`, `LICENSE` (`scene.xml`, `CHANGELOG.md`, `README.md`, `ur5e.png`는 복사하지 않음)

## 원본에서 바꾼 곳 (`ur5e.xml`)

1. `<compiler>`의 `meshdir="assets"`를 뺐다. 메시 폴더는 `scenes/desk.xml`의 `meshdir="ur5e/assets"`가 정한다.
2. `home` keyframe을 지웠다(장면의 keyframe 5개에 UR5e 관절각을 넣는다).
3. `base` 몸체에 `pos="0 0.23 0.72"`(책상 뒤 끝에서 120 mm 안쪽, 책상면 위)를 더했다. 몸체 이름 `base`는 그대로다.
4. 모든 UR5e 몸체에 `gravcomp="1"`을 더했다. 위치 명령(ctrl = 관절각)만으로 모니터 5 kg을 들고 처지지 않게 하려는 것이다.
5. `wrist_3_link`의 `attachment_site` 다음에 `<include file="../monitor.xml"/>` 한 줄을 더했다(모니터 몸체가 손끝에 달림).
