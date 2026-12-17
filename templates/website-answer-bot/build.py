"""Builds the workflows into dist/.

  python build.py        every bot, plus the one set-up workflow for all of them (00-setup)
  python build.py 05     only bot 05, plus a set-up workflow for that bot alone (00-setup-05), for working on one bot
  python build.py --only 01 03 07   those bots, plus the one set-up workflow (00-setup) holding just them
"""
import glob, importlib.util, json, os, sys, traceback

BUILD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BUILD)
from kit.kit import *          # noqa: E402
from kit.tables import SHARED  # noqa: E402

several = sys.argv[2:] if len(sys.argv) > 2 and sys.argv[1] == "--only" else []
only = "" if several else (sys.argv[1] if len(sys.argv) > 1 else "")
mods = []
for path in sorted(glob.glob(os.path.join(BUILD, "bots", "*", "bot.py"))):
    name = os.path.basename(os.path.dirname(path))
    if only and not name.startswith(only):
        continue
    if several and not any(name.startswith(p) for p in several):
        continue
    try:
        spec = importlib.util.spec_from_file_location("bot_" + name.replace("-", "_"), path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.build()
        mods.append((name, mod))
    except Exception:
        print("FAILED to build", name)
        traceback.print_exc()
        if only:
            sys.exit(1)


def setup_flow(title, key, hook, mods):
    """Creates the tables and loads the demo data. Logs (chats, handoffs, tickets, leads) are left alone."""
    f = Flow(title, key)
    f.add(sticky("About this workflow", "## Set-up\nRun this once (Execute workflow). It creates the `sc_` data tables the bots use and loads the demo data: knowledge articles, orders, accounts and the like.\n\nRun it again to put the demo data back to its starting state. Chat logs, handoffs, tickets and leads are not touched.", [-40, -220], 460, 210))
    f.add({"parameters": {}, "name": "Run by hand", "type": "n8n-nodes-base.manualTrigger", "typeVersion": 1, "position": [0, 120]})
    f.add(webhook("Run from the build tools", key, hook, [0, 320], respond="lastNode"))
    state = {"prev": ["Run by hand", "Run from the build tools"], "y": 120}

    def step(node):
        name = f.add(node)
        for p in state["prev"]:
            f.chain(p, name)
        state["prev"] = [name]

    def row(nodes):
        for i, n in enumerate(nodes):
            n["position"] = [X(1 + i), state["y"]]
            step(n)
        state["y"] += 170

    def rows_node(label, rows):
        return code(label, "// Demo data, written from the bot's own bot.py by build.py.\n"
                    "// A value like @today-5 or @today+3 becomes a date that many days from the day set-up runs,\n"
                    "// so the demo orders and bookings never go stale.\n"
                    "const today = DateTime.now().setZone('" + TZ + "');\n"
                    "const fix = v => (typeof v === 'string' && /^@today([+-]\\d+)?$/.test(v)) ? today.plus({ days: Number(v.slice(6) || 0) }).toFormat('yyyy-MM-dd') : v;\n"
                    "const rows = " + json.dumps(rows, ensure_ascii=False, indent=1) + ";\n"
                    "return rows.map(r => ({ json: Object.fromEntries(Object.entries(r).map(([k, v]) => [k, fix(v)])) }));",
                    [0, 0], alwaysOutputData=True)

    for table, columns in SHARED.items():
        row([dt_create("Create " + table, table, columns, [0, 0])])
    counts = {}
    for name, mod in mods:
        tag = name[:2]
        seed = getattr(mod, "SEED", {})
        for table, columns in getattr(mod, "TABLES", {}).items():
            nodes = [dt_create("Create " + table, table, columns, [0, 0])]
            rows = seed.get(table, [])
            if rows:
                nodes.append({"parameters": {"resource": "table", "operation": "clear", "dataTableId": {"__rl": True, "mode": "name", "value": table}},
                              "name": "Empty " + table, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": [0, 0], "executeOnce": True})
                nodes.append(rows_node("Demo rows for " + table, rows))
                nodes.append(dt_insert_items("Fill " + table, table, [0, 0]))
                counts[table] = len(rows)
            row(nodes)
        for table, rows in seed.items():
            if table not in SHARED:
                continue
            # A shared table holds several bots' rows: replace only this bot's.
            for bot in sorted(set(r["bot"] for r in rows)):
                mine = [r for r in rows if r["bot"] == bot]
                row([dt_delete("Remove old %s rows of %s (%s)" % (table, bot, tag), table, [("bot", "eq", bot)], [0, 0]),
                     rows_node("Demo %s rows of %s (%s)" % (table, bot, tag), mine),
                     dt_insert_items("Fill %s for %s (%s)" % (table, bot, tag), table, [0, 0])])
                counts[table + ":" + bot] = len(mine)
    done = code("Done", "return [{ json: { ok: true, loaded: " + json.dumps(counts) + " } }];", [X(1), state["y"]])
    step(done)
    f.save()


if only:
    setup_flow("00 Support bots: set up bot %s only (for development)" % only, "00-setup-" + only, "support-bots-setup-" + only, mods)
else:
    setup_flow("00 Support bots: set up tables and demo data", "00-setup", "support-bots-setup", mods)
