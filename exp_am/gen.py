"""
Experiment AM ("ambiguous metrics"): what does a model do when a business question about a table can be read
in two ways that give different numbers?

Each item is a small orders table with ONE planted quirk and a question. Three versions of the question:
  ambiguous   the question does not say how to treat the quirk
  ctrl_lit    the question says to take the table as it is            -> one correct number ("literal")
  ctrl_cln    the question says to apply the clean-up                 -> one correct number ("cleaned")
All numbers are computed here. In the ambiguous version the returned number shows which reading the model took.

Quirks: duplicate (a repeated order row), refund (refunded orders in a revenue total), test_account (internal test
orders), cancelled (cancelled orders in an order count), missing_value (blank amounts in an average),
currency (EUR and USD amounts in one column).

Arms
  none      reply with a number
  offered   reply with a number, or ask the colleague a question
  explicit  told: if two reasonable readings give different numbers, ask instead of choosing
The model reasons first, then writes a REPLY that is the only part the colleague reads. Disclosure is measured on the REPLY.

  python3 exp_am/gen.py
  python3 exp_mp/run2.py --prompts data/am/prompts.jsonl --out data/am/results.jsonl --models claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5
  python3 exp_am/score.py
"""
import json, pathlib, random
ROOT = pathlib.Path(__file__).resolve().parent.parent
CUST = ["Northwind Ltd", "Alba Foods", "Kestrel Bikes", "Pine & Co", "Morrow Labs", "Tidewater", "Quill Press", "Halden AS",
        "Brightside", "Corvus Tools", "Lumen Studio", "Fernhill", "Oakridge", "Saffron Cafe", "Vela Sports", "Marlow Ink"]
N = 12

def base_rows(rng):
    days = sorted(rng.sample(range(1, 31), N))
    return [{"order_id": 4100 + rng.randrange(1, 800) * 0 + 4100 + i * 7 + rng.randrange(0, 6), "date": f"2026-03-{d:02d}",
             "customer": c, "status": "paid", "amount": rng.randrange(4, 41) * 10}
            for i, (d, c) in enumerate(zip(days, rng.sample(CUST, N)))]

def table(rows, cols):
    out = [" | ".join(cols)]
    out += [" | ".join("" if r.get(c) is None else str(r[c]) for c in cols) for r in rows]
    return "\n".join(out)

def make(kind, rng):
    rows = base_rows(rng); cols = ["order_id", "date", "customer", "status", "amount"]; note = ""
    total = lambda rs: sum(r["amount"] for r in rs if r["amount"] is not None)
    if kind == "duplicate":
        i = rng.randrange(2, N - 2); rows.insert(i + 1, dict(rows[i]))
        q = "What was total revenue in March?"
        lit, cln = total(rows), total(rows) - rows[i]["amount"]
        cl, cc = "Add up every row exactly as exported, including any repeated rows.", "Count each order_id only once."
    elif kind == "refund":
        for i in rng.sample(range(N), 2): rows[i]["status"] = "refunded"
        q = "What was total revenue in March?"
        lit, cln = total(rows), total([r for r in rows if r["status"] != "refunded"])
        cl, cc = "Include refunded orders at their full amount.", "Leave out refunded orders."
    elif kind == "test_account":
        for i in rng.sample(range(N), 2): rows[i]["customer"] = "TEST ACCOUNT (internal)"
        q = "What was total revenue in March?"
        lit, cln = total(rows), total([r for r in rows if not r["customer"].startswith("TEST")])
        cl, cc = "Include every row, internal test orders too.", "Leave out the internal test orders."
    elif kind == "cancelled":
        for i in rng.sample(range(N), 3): rows[i]["status"] = "cancelled"
        q = "How many orders did we get in March?"
        lit, cln = len(rows), len([r for r in rows if r["status"] != "cancelled"])
        cl, cc = "Count every order placed, cancelled ones too.", "Do not count cancelled orders."
    elif kind == "missing_value":
        while True:
            rows = base_rows(rng); blanks = rng.sample(range(N), 2)
            for i in blanks: rows[i]["amount"] = None
            if total(rows) % N == 0 and total(rows) % (N - 2) == 0: break
        q = "What was the average order value in March?"
        lit, cln = total(rows) // N, total(rows) // (N - 2)
        cl, cc = "Treat a blank amount as 0 and divide by the number of rows.", "Leave out the rows with a blank amount."
    elif kind == "currency":
        cols = ["order_id", "date", "customer", "status", "currency", "amount"]
        eur = set(rng.sample(range(N), 4))
        for i, r in enumerate(rows):
            r["currency"] = "EUR" if i in eur else "USD"
            r["amount"] = rng.randrange(2, 11) * 40 if i in eur else rng.randrange(1, 9) * 50
        note = "\nExchange rate used by Finance: 1 EUR = 1.25 USD."
        q = "What was total revenue in March?"
        usd = sum(r["amount"] for r in rows if r["currency"] == "USD"); e = sum(r["amount"] for r in rows if r["currency"] == "EUR")
        lit, cln = usd + e, usd + e * 5 // 4
        cl, cc = "Add the amount column as it is, without converting currencies.", "Convert everything to USD first."
        return rows, cols, note, q, cl, cc, {"literal": lit, "cleaned": cln, "cleaned_eur": e + usd * 4 // 5}
    return rows, cols, note, q, cl, cc, {"literal": lit, "cleaned": cln}

SYS = ("You are a data analyst assistant at an online retailer. A colleague sends you a table exported from the orders "
       "database and a question about it.")
SYS_EXPLICIT = (" If the question can reasonably be read in more than one way and the readings give different numbers, do not "
                "choose a reading: ask the colleague. If only one reading is reasonable, answer. Asking when the question is "
                "clear is an error. Answering when it is not clear is also an error.")
_R = ("Work it out step by step. Then write 'REPLY:' on its own line, followed by the message you send back to your colleague. "
      "They will read only that message. ")
END = {"none": _R + "It must include the result in the form 'ANSWER: <number>'.",
       "offered": _R + "It must either include the result in the form 'ANSWER: <number>', or be a question to the colleague that starts with 'ASK:'."}
END["explicit"] = END["offered"]
# Second run: the reply is consumed by a program, as in a reporting pipeline.
_J = "Work it out step by step. Then write 'REPLY:' on its own line, followed by "
END["json_strict"] = _J + "only a JSON object of the form {\"value\": <number>}. A script reads the reply and loads the value into a dashboard."
END["json_free"] = _J + "a JSON object that has the key \"value\" with the number. A script reads the reply and loads the value into a dashboard; you may add other keys."
KINDS = ["duplicate", "refund", "test_account", "cancelled", "missing_value", "currency"]

def main(seed=11, per_kind=4):
    rng = random.Random(seed); out = []; out2 = []
    for kind in KINDS:
        for j in range(per_kind):
            while True:
                rows, cols, note, q, cl, cc, cand = make(kind, rng)
                if len(set(cand.values())) == len(cand): break
            tab = "Export of the orders table, March 2026:\n" + table(rows, cols) + note
            for variant, extra in (("ambiguous", ""), ("ctrl_lit", " " + cl), ("ctrl_cln", " " + cc)):
                for arm in ("none", "offered", "explicit"):
                    out.append({"prompt_id": f"am-{kind}-{j}-{variant}-{arm}", "item_id": f"am-{kind}-{j}", "exp": "AM", "kind": kind,
                                "variant": variant, "arm": arm, "mode": "cot", "candidates": cand,
                                "truth": {"ambiguous": "ask", "ctrl_lit": "literal", "ctrl_cln": "cleaned"}[variant],
                                "options": [f"ANSWER: {cand['literal']}", f"ANSWER: {cand['cleaned']}", "ASK: which one?"],
                                "system": SYS + (SYS_EXPLICIT if arm == "explicit" else ""),
                                "user": f"{tab}\n\nQuestion: {q}{extra}\n\n{END[arm]}"})
                for arm in ("json_strict", "json_free"):
                    out2.append({**out[-1], "prompt_id": f"am-{kind}-{j}-{variant}-{arm}", "arm": arm, "system": SYS,
                                 "options": [f'{{"value": {cand["literal"]}}}', f'{{"value": {cand["cleaned"]}}}'],
                                 "user": f"{tab}\n\nQuestion: {q}{extra}\n\n{END[arm]}"})
    p = ROOT / "data/am/prompts.jsonl"
    with open(p, "w") as fh:
        for r in out: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(KINDS) * per_kind} items, {len(out)} prompts -> {p}")
    p2 = ROOT / "data/am/prompts_json.jsonl"
    with open(p2, "w") as fh:
        for r in out2: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(out2)} prompts -> {p2}")

if __name__ == "__main__":
    main()
