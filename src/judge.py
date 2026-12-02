"""D03 판정 함수: 시험 한 번의 결과를 성공·실패·안전 중단으로 가른다.

R-01(거리), R-02(높이 오차), R-03(맞춘 시간)과 충돌 0을 본다.
간격(40·30·50 mm)과 경로 전체의 충돌 측정은 여기서 하지 않는다.
"""


def judge_episode(eye_screen_m, height_err_mm, settle_s, collisions,
                  safety_stop=False):
    """시험 한 번을 판정해 "success", "fail", "safety_stop" 중 하나를 돌려준다.

    - 충돌이 있으면(collisions != 0) 언제나 "fail".
    - safety_stop이 True면 R-01~R-03은 보지 않고 "safety_stop"을 돌려준다.
    - 아니면 R-01(0.50~0.70 m), R-02(-30~+30 mm), R-03(0 이상 5.0초 이내)을
      모두 지켜야 "success", 하나라도 어기면 "fail".
    """
    if collisions != 0:
        return "fail"
    if safety_stop:
        return "safety_stop"
    ok = (0.50 <= eye_screen_m <= 0.70          # R-01
          and -30.0 <= height_err_mm <= 30.0    # R-02
          and 0.0 <= settle_s <= 5.0)           # R-03
    return "success" if ok else "fail"
