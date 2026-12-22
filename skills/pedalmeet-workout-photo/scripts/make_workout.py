#!/usr/bin/env python3
"""PedalMeet 워크아웃 파일(.pedalmeet)을 만든다.

입력: 워크아웃 JSON 파일 경로 (PedalMeet 3판 꼴: name, kind?, steps. 칸 설명은 SKILL.md).
검사를 통과하면 요약을 찍고 <출력 폴더>/<이름>.pedalmeet 을 쓴다.

사용:
  python3 make_workout.py workout.json [출력 폴더]
출력 폴더를 주지 않으면 /mnt/user-data/outputs (claude.ai) 가 있으면 거기, 없으면 지금 폴더.
"""
import json
import os
import re
import sys

KINDS = {"recovery", "endurance", "tempo", "sweetspot", "threshold", "vo2max", "anaerobic", "sprint", "test"}
LEAF_TYPES = {"steady", "ramp", "free"}


class Problem(Exception):
    pass


def check_int(value, lo, hi, what):
    if not isinstance(value, int) or isinstance(value, bool) or not lo <= value <= hi:
        raise Problem(f"{what}: {value!r} (허용 {lo}~{hi} 정수)")


def check_leaf(step, where):
    kind = step.get("type")
    if kind not in LEAF_TYPES:
        raise Problem(f"{where}: type은 steady·ramp·free 중 하나 ({kind!r})")
    allowed = {"type", "dur", "pm", "hi", "from", "to", "max", "est", "cad", "role", "label", "dance", "hood"}
    extra = set(step) - allowed
    if extra:
        raise Problem(f"{where}: 모르는 칸 {sorted(extra)}")
    check_int(step.get("dur"), 5, 14_400, f"{where} dur(초)")
    if kind == "steady":
        check_int(step.get("pm"), 200, 2_500, f"{where} pm(‰)")
        if "hi" in step:
            check_int(step["hi"], step["pm"] + 1, 2_500, f"{where} hi(‰, pm보다 커야 함)")
    else:
        if "hi" in step or "pm" in step:
            raise Problem(f"{where}: pm·hi는 steady에만")
    if kind == "ramp":
        check_int(step.get("from"), 200, 2_500, f"{where} from(‰)")
        check_int(step.get("to"), 200, 2_500, f"{where} to(‰)")
    elif "from" in step or "to" in step:
        raise Problem(f"{where}: from·to는 ramp에만")
    if kind == "free":
        if "max" in step and not isinstance(step["max"], bool):
            raise Problem(f"{where}: max는 true/false")
        if "est" in step:
            check_int(step["est"], 200, 3_000, f"{where} est(‰)")
    elif "max" in step or "est" in step:
        raise Problem(f"{where}: max·est는 free에만")
    if "cad" in step:
        cad = step["cad"]
        if not isinstance(cad, dict) or set(cad) != {"low", "high"}:
            raise Problem(f"{where}: cad는 {{\"low\", \"high\"}}")
        check_int(cad["low"], 30, 200, f"{where} cad.low")
        check_int(cad["high"], cad["low"], 200, f"{where} cad.high(low 이상)")
    if "role" in step and (kind == "free" or step["role"] not in ("warmup", "cooldown")):
        raise Problem(f"{where}: role은 steady·ramp에서 warmup 또는 cooldown")
    if "label" in step and (not isinstance(step["label"], str) or not 1 <= len(step["label"]) <= 12):
        raise Problem(f"{where}: label은 1~12자 ({step.get('label')!r})")
    for flag in ("dance", "hood"):
        if flag in step and not isinstance(step[flag], bool):
            raise Problem(f"{where}: {flag}는 true/false")


def leaves(workout):
    out = []
    for node in workout["steps"]:
        if node.get("type") == "repeat":
            for k in range(node["count"]):
                out.extend(dict(kid, _rep=(k + 1, node["count"])) for kid in node["steps"])
        else:
            out.append(node)
    return out


def validate(workout):
    if not isinstance(workout, dict):
        raise Problem("맨 바깥은 JSON 객체여야 함")
    name = workout.get("name")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 30:
        raise Problem(f"name은 1~30자 ({name!r})")
    if "kind" in workout and workout["kind"] not in KINDS:
        raise Problem(f"kind는 {sorted(KINDS)} 중 하나")
    steps = workout.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 100:
        raise Problem("steps는 1~100개 (반복 묶음은 1개로 셈)")
    for i, node in enumerate(steps, 1):
        if node.get("type") == "repeat":
            if set(node) - {"type", "count", "steps"}:
                raise Problem(f"{i}번 반복: 모르는 칸")
            check_int(node.get("count"), 1, 50, f"{i}번 반복 count")
            kids = node.get("steps")
            if not isinstance(kids, list) or not 1 <= len(kids) <= 20:
                raise Problem(f"{i}번 반복: 안의 구간은 1~20개 (반복 안에 반복은 없음)")
            for j, kid in enumerate(kids, 1):
                check_leaf(kid, f"{i}번 반복의 {j}번째")
        else:
            check_leaf(node, f"{i}번 구간")
    flat = leaves(workout)
    if len(flat) > 300:
        raise Problem(f"펼친 구간이 {len(flat)}개 (300개 이하)")
    total = sum(s["dur"] for s in flat)
    if total > 4 * 3600:
        raise Problem(f"총 길이 {total // 60}분 (4시간 이하)")
    return flat, total


def intensity(step):
    """예상 IF에 쓰는 세기(FTP 대비 비율)"""
    if step["type"] == "steady":
        return (step["pm"] + step.get("hi", step["pm"])) / 2000
    if step["type"] == "ramp":
        return (step["from"] + step["to"]) / 2000
    return step.get("est", 1500 if step.get("max") else 600) / 1000


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def describe(step):
    if step["type"] == "steady":
        target = f"{step['pm'] / 10:g}%" if "hi" not in step else f"{step['pm'] / 10:g}–{step['hi'] / 10:g}%"
    elif step["type"] == "ramp":
        target = f"{step['from'] / 10:g}→{step['to'] / 10:g}%"
    else:
        target = "전력" if step.get("max") else "자유"
    bits = [step.get("label") or "", clock(step["dur"]), target]
    if "cad" in step:
        low, high = step["cad"]["low"], step["cad"]["high"]
        bits.append(f"{low}rpm" if low == high else f"{low}–{high}rpm")
    if step.get("dance"):
        bits.append("댄싱")
    if step.get("hood"):
        bits.append("후드")
    return " · ".join(b for b in bits if b)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        workout = json.load(f)
    workout.pop("format", None)
    try:
        flat, total = validate(workout)
    except Problem as error:
        print(f"검사 실패: {error}")
        sys.exit(1)
    ifv = (sum(s["dur"] * intensity(s) ** 4 for s in flat) / total) ** 0.25
    tss = round(total / 3600 * ifv * ifv * 100)
    out_dir = sys.argv[2] if len(sys.argv) > 2 else ("/mnt/user-data/outputs" if os.path.isdir("/mnt/user-data/outputs") else ".")
    os.makedirs(out_dir, exist_ok=True)
    safe = re.sub(r'[\\/:*?"<>|\s]+', "_", workout["name"].strip()).strip("_") or "workout"
    path = os.path.join(out_dir, f"{safe}.pedalmeet")
    data = {"format": "pedalmeet-workout", **workout}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"이름: {workout['name']}")
    print(f"총 {total // 60}분 {total % 60}초 · 펼친 구간 {len(flat)}개 · 예상 IF {ifv:.2f} · TSS {tss}")
    for i, step in enumerate(flat, 1):
        rep = f"[반복 {step['_rep'][0]}/{step['_rep'][1]}] " if "_rep" in step else ""
        print(f"{i:3d}. {rep}{describe(step)}")
    print(f"파일: {path}")


if __name__ == "__main__":
    main()
