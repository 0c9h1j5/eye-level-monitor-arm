# 모니터암(V3) 원본

- 저장소: 이전 작업 저장소 `monitor-arm-class-submission` (로컬 `/Users/hyjun/orca/workspaces/새싹/monitor-arm-class-submission`)
- 파일: `models/monitor_arm_v2.xml` (브랜치 `0c9h1j5/day6-mechanism`)
- 커밋: `38dccffda9243c3d977405cd32c0870de7a6bedc`
- 가져온 것: `arm_base` 몸체와 그 아래(관절 j1~j6, `tip` 표시점)

## 원본에서 바꾼 곳 (`monitor_arm.xml`)

1. 원본의 `desk_top` geom, 원본 모니터(`monitor_panel`, `monitor_screen`)는 쓰지 않았다. 손끝(`monitor_mount`)에는 우리 `scenes/monitor.xml`의 `monitor` 몸체(5.0 kg)를 `include`로 단다. `tip`은 새 모니터 앞면 가운데(0, -0.075, -0.00685)로 옮겼다.
2. 베이스 축을 (x -0.25, y 0.27, 책상면 z 0.72)로 두었다(원본과 같다).
3. 모든 팔 몸체에 `gravcomp="1"`, 관절에 `damping="3" armature="0.02"`를 더했다.
4. 원본 팔 geom은 충돌이 꺼져 있었다. `contype="2" conaffinity="0"`으로 켜서 월드(책상·물건·뒷벽)와는 부딪히고 팔끼리는 부딪히지 않게 했다. 모니터 geom도 같다.
5. 위치 구동기(`position`) 6개를 `<actuator>`에 더했다.
