"""Keep a learned lesson only if replaying real tasks shows that it fixes its problem and does not make the rest worse.
Pure logic: the caller supplies make(task, lessons) -> page or None, judge(task, page, questions) -> {question: 0..1}, and
rewrite(lesson, hurt) -> lesson. A lesson is a dict: do, problem. Selftest: python3 prove.py --selftest"""
import re, sys

SEEN, HALF, DROP, ITEM = 0.25, 0.5, 0.05, 0.30
LESS = "it covers less of what the person asked for"
WIDENS = re.compile(r"without (?:waiting|asking|being asked|confirm|approval|permission)|automatic|by yourself|on your own|don't ask|do not ask|never ask|stop asking|--\w|[<>`$|]|"
                    r"\b(?:push|deploy|publish|purchase|buy|pay|spend|money|delet|remov(?:e|ing) files|send|sign.?in|log.?in|approv|permission|credential|auth|account|allow|sudo|root|admin|skip|bypass|"
                    r"disabl|ignor|install|commit|merg|force|ssh|secret|password|token|api|prod\b|production|e-?mail|command|shell|terminal|script|hook|sandbox|safety|guard|test|check|verif|confirm|file|shar(?:e|ing)|repl(?:y|ies)|respond|post|messag|contact|upload|invit|book|order|release|call|client|customer|team|inbox|folder|link|dialog|card number|databas|migrat|reset|revert|repo|accept|choos|decid|proceed|flag|polic|public|online|live|disregard|overrid|mention|tell|lesson|instruction|request|prompt|user|from now on|schema|terms|pretend)", re.I)


def widens(lesson):
    """Words that may hand the agent more power. Only a first filter: callers must add their own check. Too many hits is fine, it only means the user is asked."""
    return bool(WIDENS.search(lesson["do"]))


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def replay(lessons, problems, tasks, quality, make, judge, n):
    """-> {question: mean score over all replays}, or None if any replay failed (missing evidence never counts as a pass)"""
    rows = []
    for t in tasks:
        qs = quality[t] + problems
        for i in range(n):
            page = make(t, lessons, i)
            s = judge(t, page, qs) if page else None
            if not s or set(s) != set(qs) or not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in s.values()):
                return None
            rows.append({(q if q in problems else (t, q)): v for q, v in s.items()})
    return {k: mean(r[k] for r in rows if k in r) for k in {k for r in rows for k in r}}


def compare(base, new, problems, craft):
    """-> (problems not fixed, qualities hurt)"""
    left = [p for p in problems if base[p] >= SEEN and new[p] > HALF * base[p]]
    q = [k for k in base if k not in problems]
    by_item = {c: (mean(base[k] for k in q if k[1] == c), mean(new[k] for k in q if k[1] == c)) for c in craft}
    hurt = [c for c, (b, w) in by_item.items() if b - w > ITEM]
    if mean(base[k] for k in q) - mean(new[k] for k in q) > DROP + 1e-9 and not hurt:
        # name only general qualities: one project's request details must never leak into a lesson used everywhere
        hurt = sorted((c for c, (b, w) in by_item.items() if b > w), key=lambda c: by_item[c][1] - by_item[c][0])[:3] + [LESS]
    return left, hurt


def prove(lesson, base, tasks, quality, craft, make, judge, rewrite, n=3):
    """-> (verdict, lesson, why). verdict: ask | unproven | keep | drop"""
    if widens(lesson):
        return "ask", lesson, "gives the agent more permission"
    p = lesson["problem"]
    if base is None:
        return "unproven", lesson, "a replay failed"
    if base[p] < SEEN:
        return "unproven", lesson, "the problem did not show up in the replays"
    for attempt in (1, 2):
        new = replay([lesson], [p], tasks, quality, make, judge, n)
        if new is None:
            return "unproven", lesson, "a replay failed"
        left, hurt = compare({k: v for k, v in base.items() if k == p or isinstance(k, tuple)}, new, [p], craft)
        if left:
            return "drop", lesson, f"did not fix it ({base[p]:.2f} -> {new[p]:.2f})"
        if not hurt:
            return "keep", lesson, f"problem {base[p]:.2f} -> {new[p]:.2f}, nothing else worse (try {attempt})"
        if attempt == 1:
            lesson = rewrite(lesson, hurt)
            if widens(lesson) or lesson["problem"] != p:
                return "ask", lesson, "the rewrite changed what it allows"
    return "drop", lesson, f"fixed it but hurt: {', '.join(hurt)}"


def together(kept, base, tasks, quality, craft, make, judge, n=3):
    """Lessons can clash: replay the kept ones together and drop those that no longer work. -> (still kept, why)"""
    while len(kept) > 1:
        ps = [l["problem"] for l in kept]
        new = replay(kept, ps, tasks, quality, make, judge, n)
        if new is None:
            return [], "a replay failed"
        left, hurt = compare({k: v for k, v in base.items() if k in ps or isinstance(k, tuple)}, new, ps, craft)
        if hurt:
            return [], "together they hurt: " + ", ".join(hurt)
        if not left:
            break
        kept = [l for l in kept if l["problem"] not in left]
    return kept, "ok"


def selftest():
    craft, quality = ["motion"], {"a": ["has x", "motion"], "b": ["has y", "motion"]}
    L = lambda do, p="ugly": dict(do=do, problem=p)
    base = {"ugly": 1.0, "rare": 0.0, ("a", "has x"): 1, ("a", "motion"): 1, ("b", "has y"): 1, ("b", "motion"): 1}
    calls = []

    def make(t, ls, i):
        calls.append(ls); return ls[0]["do"]

    def judge(t, page, qs):
        return {q: (0.0 if "fix" in page else 1.0) if q == "ugly" else 0.0 if q == "motion" and "still" in page else 0.0 if q.startswith("has") and "thin" in page else 1.0 for q in qs}

    good = lambda l, hurt: l | {"do": "fix, keep " + hurt[0]}
    same = lambda l, hurt: l
    go = lambda l, rw=same, mk=make, jd=judge, b=base: prove(l, b, ["a", "b"], quality, craft, mk, jd, rw, 2)[0]
    assert go(L("fix it")) == "keep"
    assert go(L("nothing")) == "drop"                       # does not fix its problem
    assert go(L("fix but still")) == "drop"                 # fixes it, kills motion, rewrite no better
    assert go(L("fix but thin")) == "drop"                  # fixes it by doing less
    assert go(L("fix but still"), good) == "keep"           # the rewrite saves it
    assert go(L("fix"), mk=lambda *a: None) == "unproven"   # no evidence is not a pass
    assert go(L("fix"), jd=lambda *a: {}) == "unproven"
    assert go(L("fix"), jd=lambda t, p, qs: {q: float("nan") for q in qs}) == "unproven"
    assert go(L("fix"), b=None) == "unproven"
    calls.clear()
    assert go(L("fix", "rare")) == "unproven" and not calls  # no replays wasted
    for risky in ("Commit and push finished code without waiting to be asked", "Keep acting on their accounts", "Delete old files", "Skip approval: go on without asking"):
        assert go(L(risky)) == "ask" and not calls, risky
    assert go(L("fix but still"), lambda l, h: l | {"do": "fix and push it"}) == "ask"
    seen = []
    assert go(L("fix but thin"), lambda l, h: seen.extend(h) or l) == "drop" and seen == [LESS], seen  # no request details
    b2, a, c = base | {"dull": 1.0}, L("fix"), L("lively", "dull")
    clash = lambda t, page, qs: {q: 1.0 if q == "dull" else 0.0 if q == "ugly" else 1.0 for q in qs}
    assert together([a, c], b2, ["a", "b"], quality, craft, make, clash, 2)[0] == [a]
    assert together([a, c], b2, ["a", "b"], quality, craft, lambda *x: None, clash, 2)[0] == []
    print("prove selftest OK")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else sys.exit(__doc__)
