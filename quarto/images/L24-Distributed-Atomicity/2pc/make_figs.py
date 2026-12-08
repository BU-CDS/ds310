#!/usr/bin/env python3
"""Generate the two-phase-commit step figures used by L24.

Each figure is the three-machine cluster from L21 (cluster.svg) redrawn
with, per site: a status pill for transaction T, the log records for T
on its disk, and an optional note under the CPU.  Messages are arcs to
the left of the interconnect.  Every frame has an opaque background so
that frames can be stacked in an r-stack and revealed as fragments.

Run from anywhere:  python3 make_figs.py
Writes one SVG per frame next to this script.  The fragment index given
to snap() is the fragment-index that frame carries in the .qmd.
"""
import os
from copy import deepcopy
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
REL = "images/L24-Distributed-Atomicity/2pc"

W, H = 880, 850
BUS_X = 236
NODE_X, NODE_W, NODE_H = 306, 566, 240
NODE_Y = {"A": 12, "B": 270, "C": 528}
ROW = {"A": 0, "B": 1, "C": 2}

STATUS = {  # fill, text
    "active": ("#dfe9f2", "#1c3144"),
    "preparing": ("#ffe9a8", "#5a4300"),
    "ready": ("#ffc933", "#4a3600"),
    "committed": ("#2e9e4f", "#ffffff"),
    "aborted": ("#c62828", "#ffffff"),
    "crashed": ("#c62828", "#ffffff"),
    "recovering": ("#7b2fbf", "#ffffff"),
    "blocked": ("#7b2fbf", "#ffffff"),
    "?": ("#dfe9f2", "#1c3144"),
}
MSG = {
    "prepare": "#1a5fb4",
    "ready?": "#1a5fb4",
    "ready": "#a86f00",
    "commit": "#1e8e3e",
    "abort": "#c62828",
    "do-not-commit": "#c62828",
    "ack": "#51677a",
    "T's fate?": "#7b2fbf",
    "not ready": "#51677a",
}
CAP = {"red": "#c62828", "green": "#1e8e3e", "blue": "#1a5fb4", "grey": "#33475a"}

DEFS = """<defs>
<linearGradient id="fabric" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="800">
<stop offset="0" stop-color="#1f618a"/><stop offset="0.55" stop-color="#174866"/><stop offset="1" stop-color="#102838"/></linearGradient>
<linearGradient id="chassis" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbfcfe"/><stop offset="1" stop-color="#e4ebf2"/></linearGradient>
<linearGradient id="bezel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#31485c"/><stop offset="1" stop-color="#1a2c3b"/></linearGradient>
<linearGradient id="chip" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a6aab"/><stop offset="1" stop-color="#163e6b"/></linearGradient>
<linearGradient id="cylBody" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f7fafc"/><stop offset="0.18" stop-color="#d5e1ea"/><stop offset="0.55" stop-color="#b7c8d4"/><stop offset="0.82" stop-color="#8ea4b4"/><stop offset="1" stop-color="#c5d4de"/></linearGradient>
<linearGradient id="cylTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d4e2ec"/></linearGradient>
<filter id="shadow" x="-20%" y="-20%" width="150%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#1a3044" flood-opacity="0.18"/></filter>
<style>text { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }</style>
</defs>"""

CPU = """<g transform="translate(-70 0)">
<g fill="#e6c98a" stroke="#c4a15a" stroke-width="0.6">
<rect x="116" y="60" width="8" height="12"/><rect x="136" y="60" width="8" height="12"/><rect x="156" y="60" width="8" height="12"/><rect x="176" y="60" width="8" height="12"/><rect x="196" y="60" width="8" height="12"/>
<rect x="116" y="176" width="8" height="12"/><rect x="136" y="176" width="8" height="12"/><rect x="156" y="176" width="8" height="12"/><rect x="176" y="176" width="8" height="12"/><rect x="196" y="176" width="8" height="12"/>
<rect x="90" y="86" width="12" height="8"/><rect x="90" y="106" width="12" height="8"/><rect x="90" y="126" width="12" height="8"/><rect x="90" y="146" width="12" height="8"/><rect x="90" y="166" width="12" height="8"/>
<rect x="214" y="86" width="12" height="8"/><rect x="214" y="106" width="12" height="8"/><rect x="214" y="126" width="12" height="8"/><rect x="214" y="146" width="12" height="8"/><rect x="214" y="166" width="12" height="8"/>
</g>
<rect x="100" y="70" width="116" height="108" rx="8" fill="url(#chip)"/>
<circle cx="112" cy="82" r="4" fill="#e6c98a"/>
<rect x="124" y="90" width="68" height="68" rx="5" fill="#0c2744"/>
<g fill="#3d92f0"><rect x="132" y="98" width="22" height="22" rx="2"/><rect x="162" y="98" width="22" height="22" rx="2"/><rect x="132" y="128" width="22" height="22" rx="2"/><rect x="162" y="128" width="22" height="22" rx="2"/></g>
</g>"""

DISK = """<ellipse cx="226" cy="164" rx="48" ry="15" fill="url(#cylBody)"/>
<rect x="178" y="92" width="96" height="72" fill="url(#cylBody)"/>
<line x1="178" y1="92" x2="178" y2="164" stroke="#6e8798" stroke-width="1.5"/>
<line x1="274" y1="92" x2="274" y2="164" stroke="#6e8798" stroke-width="1.5"/>
<path d="M178 164 A48 15 0 0 0 274 164" fill="none" stroke="#6e8798" stroke-width="1.5"/>
<ellipse cx="226" cy="92" rx="48" ry="15" fill="url(#cylTop)" stroke="#6e8798" stroke-width="1.5"/>
<ellipse cx="209" cy="88" rx="18" ry="6" fill="#ffffff" opacity="0.55"/>
<text x="226" y="216" text-anchor="middle" fill="#1c3144" font-size="30" font-weight="600">log</text>
<path d="M274 128 H288" stroke="#6e8798" stroke-width="3"/>
<rect x="288" y="52" width="268" height="180" rx="10" fill="#f3f6f9" stroke="#b9c7d3" stroke-width="1.5"/>"""


def pill_w(text, size, pad=26):
    return int(len(text) * size * 0.58 + pad)


def node(name, s):
    """s: dict(role, status, log, hl, mem, note, note_color, crashed, dim)"""
    y = NODE_Y[name]
    out = [f'<g transform="translate({NODE_X} {y})"' + (' opacity="0.3"' if s.get("dim") else "") + ">"]
    out.append('<rect x="-8" y="104" width="20" height="32" rx="4" fill="#143044"/>')
    out.append(f'<g filter="url(#shadow)"><rect width="{NODE_W}" height="{NODE_H}" rx="18" fill="url(#chassis)"/></g>')
    out.append(f'<path d="M18 0 H{NODE_W-18} Q{NODE_W} 0 {NODE_W} 18 V48 H0 V18 Q0 0 18 0 Z" fill="url(#bezel)"/>')
    title = f'<tspan font-weight="700">Site {name}</tspan>'
    if s.get("role"):
        title += f'<tspan font-weight="400" fill="#bfe9f5">  {escape(s["role"])}</tspan>'
    out.append(f'<text x="20" y="25" fill="#ffffff" font-size="29" dominant-baseline="middle">{title}</text>')
    out.append(CPU)
    crashed = s.get("crashed")
    note = s.get("note")
    if note:
        out.append(f'<text x="88" y="216" text-anchor="middle" fill="{s.get("note_color", "#a00")}" '
                   f'font-size="30" font-weight="700" font-style="italic">{escape(note)}</text>')
    else:
        out.append('<text x="88" y="216" text-anchor="middle" fill="#1c3144" font-size="30" font-weight="600">CPU</text>')
    if crashed:
        # memory and CPU state are lost; the disk (drawn after) survives
        out.append(f'<path d="M0 48 H{NODE_W} V{NODE_H-18} Q{NODE_W} {NODE_H} {NODE_W-18} {NODE_H} H18 Q0 {NODE_H} 0 {NODE_H-18} Z" fill="#74808a" opacity="0.5"/>')
        out.append('<path d="M40 76 L136 172 M136 76 L40 172" stroke="#c62828" stroke-width="14" stroke-linecap="round"/>')
    out.append(DISK)
    ys = [58, 101, 144, 187]
    log = s.get("log", [])
    assert len(log) <= 4, log
    for i, rec in enumerate(log):
        hl = i in s.get("hl", ())
        mem = i in s.get("mem", ())
        if hl:
            style = 'fill="#fff1c2" stroke="#d99a00" stroke-width="3.5"'
        elif mem:
            style = 'fill="#ffffff" stroke="#7d8f9d" stroke-width="2.5" stroke-dasharray="7 5"'
        else:
            style = 'fill="#ffffff" stroke="#8ea4b4" stroke-width="1.5"'
        out.append(f'<rect x="296" y="{ys[i]}" width="252" height="38" rx="6" {style}/>')
        out.append(f'<text x="422" y="{ys[i]+20}" text-anchor="middle" dominant-baseline="middle" fill="#1c3144" '
                   f'font-size="28" font-weight="{700 if hl else 500}"'
                   + (' font-style="italic"' if mem else "") + f'>{escape(rec)}</text>')
    status = "crashed" if crashed else s.get("status")
    if status:
        label = status if status in ("crashed", "recovering") else f"T: {status}"
        if status == "?":
            label = "T: ?"
        fill, fg = STATUS[status]
        w = pill_w(label, 25)
        out.append(f'<rect x="{NODE_W-12-w}" y="6" width="{w}" height="36" rx="18" fill="{fill}"/>')
        out.append(f'<text x="{NODE_W-12-w/2}" y="25" text-anchor="middle" dominant-baseline="middle" '
                   f'fill="{fg}" font-size="25" font-weight="700">{escape(label)}</text>')
    out.append("</g>")
    return "\n".join(out)


def message(i, src, dst, label):
    color = MSG[label]
    top, bot = sorted((src, dst), key=ROW.get)
    span = ROW[bot] - ROW[top]
    c = 290 if span == 2 else 130
    y0 = NODE_Y[top] + 120 + (-13 if span == 2 else 13)
    y1 = NODE_Y[bot] + 120
    ya, yb = (y0, y1) if src == top else (y1, y0)
    x = BUS_X - 3
    # stop the stroke short of the bus so the arrowhead tip lands on it
    out = [f'<marker id="ah{i}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="5" markerHeight="5" orient="auto">'
           f'<path d="M0 0 L12 6 L0 12 Z" fill="{color}"/></marker>']
    out.append(f'<path d="M{x} {ya} C{x-c} {ya} {x-c} {yb} {x} {yb}" fill="none" stroke="{color}" '
               f'stroke-width="6" stroke-linecap="round" marker-end="url(#ah{i})"/>')
    s = 0.85  # label sits near the lower (participant) end
    lx = x - 3 * s * (1 - s) * c
    ly = y0 + (y1 - y0) * (3 * s * s - 2 * s ** 3)
    w = pill_w(label, 26, 22)
    lx = max(6 + w / 2, min(lx, 222 - w / 2))
    out.append(f'<rect x="{lx-w/2:.0f}" y="{ly-21:.0f}" width="{w}" height="42" rx="21" fill="#ffffff" stroke="{color}" stroke-width="3"/>')
    out.append(f'<text x="{lx:.0f}" y="{ly+1:.0f}" text-anchor="middle" dominant-baseline="middle" fill="{color}" '
               f'font-size="26" font-weight="700">{escape(label)}</text>')
    return "\n".join(out)


def render(frame):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(frame["alt"])}">',
           DEFS, f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    out.append(f'<rect x="{BUS_X}" y="12" width="26" height="756" rx="13" fill="url(#fabric)"/>')
    out.append(f'<rect x="{BUS_X+9}" y="28" width="8" height="724" rx="4" fill="#7eebf5" opacity="0.9"/>')
    for n in "ABC":
        yc = NODE_Y[n] + 120
        x0, x1 = BUS_X + 26, NODE_X - 8
        for col, sw, op in (("#49d6ea", 18, 0.18), ("#123044", 12, 1), ("#49d6ea", 5, 1), ("#e7fdff", 1.6, 0.85)):
            out.append(f'<path d="M{x0} {yc} H{x1}" stroke="{col}" stroke-width="{sw}" opacity="{op}" stroke-linecap="round" fill="none"/>')
        out.append(f'<circle cx="{x0}" cy="{yc}" r="7" fill="#49d6ea"/>')
    for n in "ABC":
        out.append(node(n, frame["sites"][n]))
    for i, (src, dst, label) in enumerate(frame.get("msgs", [])):
        out.append(message(i, src, dst, label))
    cap = frame.get("caption")
    if cap:
        text, color = cap
        col = CAP[color]
        out.append(f'<rect x="6" y="790" width="{W-12}" height="52" rx="12" fill="{col}" opacity="0.1"/>')
        out.append(f'<rect x="6" y="790" width="{W-12}" height="52" rx="12" fill="none" stroke="{col}" stroke-width="2.5"/>')
        out.append(f'<text x="{W/2}" y="817" text-anchor="middle" dominant-baseline="middle" fill="{col}" '
                   f'font-size="29" font-weight="700">{escape(text)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- frames

STACKS = {}  # stack name -> list of dict(file, index, alt)


class Scene:
    """Mutable picture of the three sites; snap() records a frame."""

    def __init__(self, stack, coord=True, own=False):
        self.stack = stack
        STACKS.setdefault(stack, [])
        self.sites = {n: dict(status="active", log=[], hl=set(), mem=set()) for n in "ABC"}
        if coord:
            self.sites["A"]["role"] = "(coordinator)"
        for n in ("ABC" if (own or not coord) else "BC"):
            self.sites[n]["log"] = ["update T"]
        self.msgs = []
        self.caption = None

    def set(self, names, **kw):
        for n in names:
            self.sites[n].update(kw)
        return self

    def clear(self, names="ABC", *keys):
        for n in names:
            for k in keys:
                self.sites[n].pop(k, None)
        return self

    def log(self, names, rec):
        """Append a record; it is the highlighted (just written) one."""
        for n in names:
            self.sites[n]["log"] = self.sites[n]["log"] + [rec]
            self.sites[n]["hl"] = self.sites[n]["hl"] | {len(self.sites[n]["log"]) - 1}
        return self

    def step(self):
        """Start a new step: drop highlights, messages and caption."""
        for s in self.sites.values():
            s["hl"] = set()
        self.msgs = []
        self.caption = None
        return self

    def snap(self, index, alt):
        k = len(STACKS[self.stack]) + 1
        name = f"{self.stack}-{k}.svg"
        frame = dict(sites=deepcopy(self.sites), msgs=list(self.msgs), caption=self.caption, alt=alt)
        with open(os.path.join(HERE, name), "w") as f:
            f.write(render(frame))
        STACKS[self.stack].append(dict(file=f"{REL}/{name}", index=index, alt=alt))
        return self


def build():
    # --- Distributed Atomicity: why local recovery is not enough
    s = Scene("da", coord=False)
    s.caption = ("each site logs and recovers its own subtxn", "grey")
    s.snap(None, "Three sites, each with its own log holding an update record for transaction T.")
    s.step().log("AB", "commit T").log("C", "abort T")
    s.set("AB", status="committed").set("C", status="aborted")
    s.caption = ("not atomic: T took effect at only some sites", "red")
    s.snap(1, "Sites A and B have committed T but site C has aborted it.")
    s = Scene("da", coord=False)
    s.log("ABC", "commit T").set("ABC", status="committed")
    s.caption = ("all of the subtxns commit ...", "green")
    s.snap(2, "All three sites have committed T.")
    s = Scene("da", coord=False)
    s.log("ABC", "abort T").set("ABC", status="aborted")
    s.caption = ("... or none of them do", "green")
    s.snap(3, "All three sites have aborted T.")

    # --- 2PC overview
    s = Scene("ov")
    s.snap(None, "Coordinator site A and sites B and C, each with an active subtransaction of T.")
    s.msgs = [("A", "B", "ready?"), ("A", "C", "ready?")]
    s.snap(1, "The coordinator asks sites B and C whether they are ready.")
    s.step().set("BC", status="ready")
    s.snap(2, "Sites B and C put their subtransactions in the ready state.")
    s.msgs = [("B", "A", "ready"), ("C", "A", "ready")]
    s.snap(3, "Sites B and C send ready messages to the coordinator.")
    s.step().set("ABC", status="committed")
    s.msgs = [("A", "B", "commit"), ("A", "C", "commit")]
    s.caption = ("all sites ready: every subtxn commits", "green")
    s.snap(4, "The coordinator sends commit messages and all three sites commit T.")
    s.step().set("ABC", status="aborted")
    s.msgs = [("A", "B", "abort"), ("A", "C", "abort")]
    s.caption = ("some site not ready: every subtxn aborts", "red")
    s.snap(5, "The coordinator sends abort messages and all three sites abort T.")

    # --- preparing a subtransaction
    s = Scene("pp")
    s.set("BC", log=["update T", "update T"], mem={0, 1})
    s.msgs = [("A", "B", "ready?"), ("A", "C", "ready?")]
    s.caption = ("dashed: log record is still only in memory", "grey")
    s.snap(None, "Sites B and C have been asked if they are ready; their update log records are still in memory.")
    s.step().set("BC", mem=set(), hl={0, 1}, status="ready")
    s.caption = ("log records forced to disk: can now commit or roll back", "green")
    s.snap(1, "Sites B and C force their log records to disk and enter the ready state.")
    s.step().set("BC", note="waiting")
    s.msgs = [("B", "A", "ready"), ("C", "A", "ready")]
    s.snap(3, "Sites B and C send ready messages and wait.")

    # --- Phase I: prepare
    s = Scene("p1")
    s.snap(None, "Coordinator A with an empty log; sites B and C each have an update record for T.")
    s.log("A", "prepare T").set("A", status="preparing")
    s.snap(1, "The coordinator writes a prepare record to its log.")
    s.step()
    s.msgs = [("A", "B", "prepare"), ("A", "C", "prepare")]
    s.snap(2, "The coordinator sends prepare messages to sites B and C.")
    s.step().set("BC", note="preparing")
    s.snap(4, "Sites B and C prepare their subtransactions.")
    s.step().log("BC", "ready T").set("BC", status="ready").clear("BC", "note")
    s.snap(5, "Sites B and C write ready records to their logs.")
    s.step().set("BC", note="waiting")
    s.msgs = [("B", "A", "ready"), ("C", "A", "ready")]
    s.snap(6, "Sites B and C send ready messages to the coordinator and wait.")

    # --- Phase I: a site that must abort
    s = Scene("p1b")
    s.log("A", "prepare T").set("A", status="preparing")
    s.log("B", "ready T").set("B", status="ready", note="waiting").step()
    s.msgs = [("A", "C", "prepare")]
    s.snap(None, "Site B is ready and waiting; site C has received the prepare message but cannot commit.")
    s.step().log("C", "do-not-commit T")
    s.snap(1, "Site C writes a do-not-commit record to its log.")
    s.step()
    s.msgs = [("C", "A", "do-not-commit")]
    s.snap(2, "Site C sends a do-not-commit message to the coordinator.")
    s.set("C", status="aborted", note="undo")
    s.snap(4, "Site C aborts its subtransaction right away.")

    # --- Phase II: commit
    s = Scene("p2c")
    s.log("A", "prepare T").set("A", status="preparing")
    s.log("BC", "ready T").set("BC", status="ready", note="waiting").step()
    s.msgs = [("B", "A", "ready"), ("C", "A", "ready")]
    s.snap(None, "The coordinator has received ready messages from sites B and C.")
    s.step().log("A", "commit T").set("A", status="committed")
    s.caption = ("T is now officially committed", "green")
    s.snap(2, "The coordinator writes a commit record; T is officially committed.")
    s.step()
    s.msgs = [("A", "B", "commit"), ("A", "C", "commit")]
    s.snap(3, "The coordinator sends commit messages to sites B and C.")
    s.step().log("BC", "commit T").set("BC", status="committed").clear("BC", "note")
    s.snap(4, "Sites B and C write commit records and commit their subtransactions.")

    # --- Phase II: abort
    s = Scene("p2a")
    s.log("A", "prepare T").set("A", status="preparing")
    s.log("B", "ready T").set("B", status="ready", note="waiting")
    s.log("C", "do-not-commit T").set("C", status="aborted").step()
    s.msgs = [("B", "A", "ready"), ("C", "A", "do-not-commit")]
    s.snap(None, "Site B has sent a ready message, but site C has sent a do-not-commit message.")
    s.step().log("A", "abort T").set("A", status="aborted")
    s.snap(1, "The coordinator writes an abort record.")
    s.step()
    s.msgs = [("A", "B", "abort"), ("A", "C", "abort")]
    s.snap(2, "The coordinator sends abort messages to sites B and C.")
    s.step().log("BC", "abort T").set("B", status="aborted", note="undo")
    s.snap(3, "Sites B and C write abort records; site B rolls back its subtransaction.")

    # --- recovery, cases 1-3
    def done(s, outcome):
        s.log("A", "prepare T").log("A", f"{outcome} T")
        s.log("B", "ready T").log("B", f"{outcome} T")
        s.set("AB", status="committed" if outcome == "commit" else "aborted")
        return s.step()

    s = Scene("rc")
    s.set("AB", dim=True, status=None)
    s.set("C", crashed=True, log=["update T", ". . .", "? ? ?"], hl={2})
    s.caption = ("what is C's last log record for T?", "grey")
    s.snap(None, "Site C has crashed; the last record for T in its log is unknown.")

    s = done(Scene("rc"), "commit")
    s.log("C", "ready T").step().log("C", "commit T").set("C", status="committed", note="redo")
    s.snap(1, "Case 1: site C's last record for T is a commit record, so it redoes its subtransaction.")
    s = done(Scene("rc"), "abort")
    s.log("C", "ready T").step().log("C", "abort T").set("C", status="aborted", note="undo")
    s.snap(2, "Case 2: site C's last record for T is an abort record, so it undoes its subtransaction.")
    s = done(Scene("rc"), "abort")
    s.log("C", "do-not-commit T").set("C", status="aborted", note="undo")
    s.snap(3, "Case 3: site C's last record for T is a do-not-commit record, so it undoes its subtransaction.")

    # --- recovery, case 4
    s = Scene("rc4")
    s.set("AB", dim=True, status=None)
    s.set("C", hl={0}, status="aborted", note="undo")
    s.snap(None, "Case 4: site C's last record for T is an update record, so it undoes its subtransaction.")
    s = done(Scene("rc4"), "abort")
    s.set("C", hl={0}, status="aborted", note="undo")
    s.caption = ("A heard nothing from C, so it assumed do-not-commit", "grey")
    s.snap(1, "Two-phase commit already finished: the coordinator and site B aborted T.")
    s = Scene("rc4")
    s.log("A", "prepare T").set("A", status="preparing")
    s.log("B", "ready T").set("B", status="ready", note="waiting").step()
    s.log("C", "do-not-commit T").set("C", status="aborted", note="undo")
    s.msgs = [("C", "A", "do-not-commit")]
    s.snap(3, "Two-phase commit still in progress: site C aborts and votes do-not-commit.")

    # --- recovery, case 5
    s = Scene("rc5")
    s.set("AB", dim=True, status=None)
    s.log("C", "ready T").set("C", status="ready", note="?")
    s.snap(None, "Case 5: site C's last record for T is a ready record.")
    s = done(Scene("rc5"), "commit")
    s.log("C", "ready T").step().set("C", status="ready", note="?")
    s.msgs = [("C", "A", "T's fate?")]
    s.snap(1, "Site C asks the coordinator what happened to T.")
    s.step().log("C", "commit T").set("C", status="committed", note="redo")
    s.msgs = [("A", "C", "commit")]
    s.snap(2, "The coordinator replies that T committed; site C writes a commit record and redoes T.")
    s = done(Scene("rc5"), "commit")
    s.set("AB", crashed=True)
    s.log("C", "ready T").step().set("C", status="ready", note="blocked")
    s.caption = ("C cannot reach any other site, so it must block", "red")
    s.snap(4, "Sites A and B are down, so site C must block.")

    # --- coordinator failure, cases 1 and 2
    s = Scene("cf")
    s.set("A", crashed=True)
    s.caption = ("the coordinator has crashed", "red")
    s.snap(None, "Coordinator A has crashed; sites B and C each have an active subtransaction of T.")
    s.step().log("BC", "abort T").set("BC", status="aborted", note="undo")
    s.snap(1, "Case 1: sites B and C never received a prepare message, so they abort their subtransactions.")
    s = Scene("cf")
    s.set("A", crashed=True, log=["prepare T"])
    s.set("BC", note="preparing")
    s.msgs = [("A", "B", "prepare"), ("A", "C", "prepare")]
    s.snap(2, "Case 2: sites B and C received prepare messages before the coordinator crashed but have not sent ready messages.")
    s.step().log("BC", "abort T").set("BC", status="aborted", note="undo")
    s.snap(3, "Sites B and C abort their subtransactions.")

    # --- coordinator failure, case 3: poll the other sites
    def poll(stack):
        s = Scene(stack)
        s.set("A", crashed=True, log=["prepare T"])
        s.log("B", "ready T").set("B", status="ready", note="waiting")
        return s.step()

    def asks(s):
        s.set("A", log=["prepare T", "? ? ?"])
        s.set("C", status="?", log=["update T", "? ? ?"])
        s.msgs = [("B", "C", "T's fate?")]
        s.snap(None, "Coordinator A has crashed; site B is ready and asks site C what happened to T.")

    asks(poll("cf3"))
    for k, outcome in ((1, "commit"), (3, "abort")):
        s = poll("cf3")
        done_status = "committed" if outcome == "commit" else "aborted"
        s.log("A", f"{outcome} T").log("C", "ready T").step()
        s.log("C", f"{outcome} T").set("C", status=done_status)
        s.msgs = [("C", "B", outcome)]
        s.snap(k, f"Site C has {'a commit' if outcome == 'commit' else 'an abort'} record for T and tells site B.")
        s.step().log("B", f"{outcome} T")
        s.set("B", status=done_status, note="redo" if outcome == "commit" else "undo")
        s.snap(k + 1, f"Site B writes {'a commit' if outcome == 'commit' else 'an abort'} record for T.")

    asks(poll("cf3b"))
    s = poll("cf3b")
    s.set("C", hl={0})
    s.msgs = [("C", "B", "not ready")]
    s.snap(1, "Site C has no ready record for T and tells site B.")
    s.step().log("BC", "abort T").set("BC", status="aborted", note="undo")
    s.snap(2, "Sites B and C abort their subtransactions.")
    s = poll("cf3b")
    s.set("A", log=["prepare T", "? ? ?"])
    s.log("C", "ready T").set("C", status="ready", note="waiting")
    s.msgs = [("C", "B", "ready")]
    s.snap(3, "Site C also has only a ready record for T.")
    s.step().set("BC", note="blocked")
    s.caption = ("A may have committed or aborted T: B and C must wait", "red")
    s.snap(4, "Sites B and C cannot decide and must wait for the coordinator to recover.")

    # --- worked example
    s = Scene("ex", own=True)
    s.snap(None, "Sites A, B and C each have an active subtransaction of T; A is the coordinator.")
    s.log("A", "prepare T")
    s.msgs = [("A", "B", "prepare"), ("A", "C", "prepare")]
    s.snap(1, "Site A writes a prepare record and sends prepare messages to B and C.")
    s.set("A", status="ready")
    s.snap(2, "Site A puts its own subtransaction in the ready state.")
    s.step().log("BC", "ready T").set("BC", status="ready")
    s.snap(3, "Sites B and C write ready records and enter the ready state.")
    s.step()
    s.msgs = [("B", "A", "ready"), ("C", "A", "ready")]
    s.snap(4, "Sites B and C send ready messages to site A.")
    ex1 = deepcopy(s.sites)

    s = Scene("exb", own=True)
    s.sites = ex1
    s.msgs = [("B", "A", "ready"), ("C", "A", "ready")]
    s.snap(None, "All three subtransactions are ready and A has both ready messages.")
    s.step().log("A", "commit T").set("A", status="committed")
    s.caption = ("T is now officially committed", "green")
    s.snap(1, "Site A writes its commit record; T is officially committed.")
    s.step()
    s.msgs = [("A", "B", "commit"), ("A", "C", "commit")]
    s.snap(2, "Site A sends commit messages to sites B and C.")
    s.step().log("B", "commit T").set("B", status="committed")
    s.snap(3, "Site B writes its commit record.")
    s.step().set("C", crashed=True)
    s.caption = ("C crashes before writing its commit record", "red")
    s.snap(4, "Site C crashes with a ready record as its last record for T.")
    s.step().set("C", crashed=False, status="recovering", hl={1})
    s.msgs = [("C", "A", "T's fate?")]
    s.snap(5, "During recovery, site C finds the ready record and asks site A about T.")
    s.step().log("C", "commit T").set("C", status="committed", note="redo")
    s.msgs = [("A", "C", "commit")]
    s.snap(6, "Site A answers commit; site C writes a commit record and redoes T.")

    # --- acks and the end record
    s = Scene("ack")
    s.log("A", "prepare T").log("A", "commit T").log("BC", "ready T").log("BC", "commit T")
    s.set("ABC", status="committed").step()
    s.msgs = [("A", "B", "commit"), ("A", "C", "commit")]
    s.snap(None, "All three sites have committed T.")
    s.step()
    s.msgs = [("B", "A", "ack"), ("C", "A", "ack")]
    s.snap(1, "Sites B and C send ack messages to the coordinator.")
    s.step().log("A", "end T")
    s.snap(2, "The coordinator writes an end record for T.")



# ------------------------------------------------- two generals figure

def two_generals():
    """Three frames for the Two Generals slide: setup, then messengers."""
    A, B, RED = "#1a5fb4", "#a86f00", "#c62828"

    def camp(x, color, name):
        return (f'<path d="M{x-44} 322 L{x} 262 L{x+44} 322 Z" fill="#fbfcfe" stroke="#31485c" stroke-width="3"/>'
                f'<path d="M{x} 322 V292" stroke="#31485c" stroke-width="3"/>'
                f'<path d="M{x} 262 V222" stroke="#31485c" stroke-width="3"/>'
                f'<path d="M{x} 222 L{x+34} 232 L{x} 244 Z" fill="{color}"/>'
                f'<text x="{x}" y="372" text-anchor="middle" fill="#ffffff" font-size="30" font-weight="700">{name}</text>')

    def arrow(i, y, x0, x1, color, label, lost=False):
        end = (x0 + x1) / 2 + (40 if x1 > x0 else -40) if lost else x1
        out = (f'<marker id="g{i}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="3.6" markerHeight="3.6" orient="auto">'
               f'<path d="M0 0 L12 6 L0 12 Z" fill="{color}"/></marker>')
        dash = ' stroke-dasharray="14 10"' if lost else ""
        mark = "" if lost else f' marker-end="url(#g{i})"'
        out += f'<path d="M{x0} {y} H{end}" stroke="{color}" stroke-width="6" stroke-linecap="round"{dash}{mark}/>'
        w = pill_w(label, 26, 26)
        lx = 440 if not lost else (x0 + end) / 2 - (30 if x1 > x0 else -30)
        out += f'<rect x="{lx-w/2:.0f}" y="{y-21}" width="{w}" height="42" rx="21" fill="#ffffff" stroke="{color}" stroke-width="3"/>'
        out += (f'<text x="{lx:.0f}" y="{y+1}" text-anchor="middle" dominant-baseline="middle" fill="{color}" '
                f'font-size="26" font-weight="700">{escape(label)}</text>')
        if lost:
            out += (f'<path d="M{end-18} {y-18} L{end+18} {y+18} M{end+18} {y-18} L{end-18} {y+18}" '
                    f'stroke="{RED}" stroke-width="9" stroke-linecap="round"/>')
        return out

    frames = [
        ([], "Two armies camp on hills on either side of a valley that holds an enemy city."),
        ([(60, 190, 690, A, "attack at dawn", False)],
         "General A sends a messenger to General B with the message attack at dawn."),
        ([(60, 190, 690, A, "attack at dawn", False), (120, 690, 190, B, "got it", False)],
         "General B sends a messenger back to acknowledge the message."),
        ([(60, 190, 690, A, "attack at dawn", False), (120, 690, 190, B, "got it", False),
          (180, 190, 690, A, "got your ack", True)],
         "General A's acknowledgement of the acknowledgement is captured in the valley."),
    ]
    for k, (arrows, alt) in enumerate(frames, 1):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 640" role="img" aria-label="{escape(alt)}">',
               '<defs><style>text { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }</style></defs>',
               '<rect width="880" height="640" fill="#ffffff"/>',
               # valley floor, then the two hills
               '<path d="M0 640 V560 H880 V640 Z" fill="#cfd9c4"/>',
               '<path d="M0 640 V330 Q130 300 250 330 Q330 360 360 640 Z" fill="#4f7d4a"/>',
               '<path d="M880 640 V330 Q750 300 630 330 Q550 360 520 640 Z" fill="#4f7d4a"/>',
               # enemy city: wall with battlements and two towers
               '<path d="M372 600 V520 H388 V506 H404 V520 H420 V506 H436 V520 H452 V506 H468 V520 H484 V506 H500 V520 H508 V600 Z" fill="#8a4b3a"/>',
               '<rect x="362" y="490" width="26" height="110" fill="#6e3a2c"/><rect x="492" y="490" width="26" height="110" fill="#6e3a2c"/>',
               '<path d="M428 600 V566 Q440 548 452 566 V600 Z" fill="#2a1a14"/>',
               '<text x="440" y="476" text-anchor="middle" fill="#6e3a2c" font-size="28" font-weight="700">enemy city</text>',
               camp(140, A, "General A"), camp(740, B, "General B")]
        for i, a in enumerate(arrows):
            y, x0, x1, color, label, lost = a
            out.append(arrow(i, y, x0, x1, color, label, lost))
        out.append("</svg>")
        with open(os.path.join(HERE, f"tg-{k}.svg"), "w") as f:
            f.write("\n".join(out) + "\n")
        STACKS.setdefault("tg", []).append(dict(file=f"{REL}/tg-{k}.svg", index=None if k == 1 else k - 1, alt=alt))


if __name__ == "__main__":
    for f in os.listdir(HERE):
        if f.endswith(".svg"):
            os.remove(os.path.join(HERE, f))
    build()
    two_generals()
    print({k: len(v) for k, v in STACKS.items()})
