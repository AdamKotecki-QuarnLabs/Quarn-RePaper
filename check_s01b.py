"""Audit the published S01b counts, without reading any private images."""
import json
from pathlib import Path
from math import isfinite

ROOT = Path(__file__).parent / "docs" / "S01b"
FIELDS = ("targets", "correct", "refused", "wrong", "controls", "controls_accepted")
SIZES = {"4x12", "2x10", "4x40"}


def validate(row, expected):
    for name in FIELDS:
        if type(row[name]) is not int or row[name] < 0:
            raise ValueError(f"invalid count in {name}")
    if (row["targets"], row["controls"]) != expected:
        raise ValueError("unexpected denominators")
    if row["correct"] + row["refused"] + row["wrong"] != row["targets"]:
        raise ValueError("missing or duplicate outcomes")
    if row["controls_accepted"] > row["controls"]:
        raise ValueError("too many controls")
    e = row["max_error_correct_mm"]
    if row["correct"] == 0:
        if e is not None:
            raise ValueError("no valid observations")
    elif not (isinstance(e, (int,float)) and isfinite(e) and 0 <= e <= .25):
        raise ValueError("error outside tolerance")


def audit():
    def read(name):
        return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))
    main, holdout, stress = map(read, ("results", "holdout", "stress"))
    if set(main) != {f"{s}_{r}" for s in SIZES for r in
                     ("600_clean","600_noise","300_noise")}:
        raise ValueError("missing primary scenario")
    if set(holdout) != SIZES or set(stress) != SIZES:
        raise ValueError("missing size")
    for pair in stress.values():
        if set(pair) != {"corrected","uncorrected"}:
            raise ValueError("unpaired scale test")
    groups = {"main":main, "holdout":holdout,
              **{case:{s:stress[s][case] for s in SIZES}
                 for case in ("uncorrected","corrected")}}
    output = {}
    for name,group in groups.items():
        for row in group.values():
            validate(row, (36,12) if name=="main" else (24,8))
        output[name]={f:sum(row[f] for row in group.values()) for f in FIELDS}
    return output


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
