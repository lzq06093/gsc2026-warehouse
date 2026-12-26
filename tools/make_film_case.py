"""Generate a repeatable synthetic demonstration with three kinds of recall."""
import argparse
from pathlib import Path

import reference_islands as ref
from reference_orders import seeded_order


def base(seed):
    orders, pallets = [], []
    for k, label in enumerate(("AZ", "BR", "CY", "DN")):
        start = 1+90*k
        arrival = seeded_order(16, seed+k)
        boxes = [[280, 190, 180, 2+(i%4), start+8*i] for i in arrival]
        orders.append(dict(orderId=label, knownS=0, dueS=5400+600*k, boxes=boxes))
        slots = [[i+1, 290*(i%4), 195*(i//4), 0, 0] for i in range(len(boxes))]
        pallets.append(dict(palletId=label+"-P01", boxes=slots))
    return dict(name=f"film-{seed}", robots=len(ref.HOMES), slotCount=len(ref.SLOTS),
                stops=[[3, 440, 90]], labels=[["DN-008", "unreadable"]],
                orders=orders, pallets=pallets, recalls=[["AZ-014", 215], ["AZ-006", 305], ["BR-001", 580]], arm=[])


SEED = 34021
FIX = Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"island_film.json"


def film():
    case = base(SEED)
    # A scripted extraction reply on one flat deck. Every survivor stays in place.
    case["arm"] = [dict(timeS=910, palletId="BR-P01", want=["BR-001"], ok=True, takesS=46,
                        back=[["BR-001", 31]], decks=[case["pallets"][1]["boxes"][1:]])]
    run = ref.simulate(case)
    assert [q[2] for q in run["requests"]] == ["stored", "staged", "stacking"]
    assert all(q[3] == "Completed" for q in run["requests"])
    assert run["report"]["problems"]["unreadable"] == 1
    assert run["report"]["endS"] == ref.CLOCK.truck
    assert any(e.endswith("|passed") for e in run["events"])
    return dict(schema="islands/1", cases=[run])


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args(argv)
    data = film()
    encoded = ref.fixture_bytes(data)
    if args.write:
        FIX.write_bytes(encoded)
    elif encoded != FIX.read_bytes():
        raise ValueError("Film history mismatch")
    run = data["cases"][0]
    print(run["name"], "events", len(run["events"]), "jobs", len(run["jobs"]), "end", run["report"]["endS"])


if __name__ == "__main__":
    main()
