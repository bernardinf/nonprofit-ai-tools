"""The shared kit: every bot's n8n workflow is written by a small Python file that uses these helpers.

Edit the bot's own folder (bots/NN-name/), then run `python build.py`. Never edit the JSON in dist/ by hand.
"""
import json, os, uuid

TZ = "America/Toronto"          # Montreal time
MODEL = "gpt-4.1-mini"          # one place to change the model for every bot (see README: retiring 2027-01-14)
EMBED_MODEL = "text-embedding-3-small"
OPENAI = "https://api.openai.com/v1"
ALERT_TO = "team@example.org"   # where "needs a person" emails go: set your team's address

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
DIST = os.path.join(BUILD, "dist")
LIB = open(os.path.join(HERE, "lib.js"), encoding="utf-8").read().replace("%TZ%", TZ).replace("%MODEL%", MODEL)

# Optional: saved credentials on your n8n (ids and names, not secrets), in n8n-credentials.json beside build.py.
CREDS_FILE = os.path.join(BUILD, "n8n-credentials.json")
CREDS = json.load(open(CREDS_FILE, encoding="utf-8")) if os.path.exists(CREDS_FILE) else {}
NODE_CRED = {
    "n8n-nodes-base.gmail": "gmailOAuth2",
    "n8n-nodes-base.telegram": "telegramApi",
    "n8n-nodes-base.telegramTrigger": "telegramApi",
    "@n8n/n8n-nodes-langchain.lmChatOpenAi": "openAiApi",
}


def uid(*parts):
    """A stable id, so rebuilding a workflow keeps its webhook addresses."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "support-chatbots/" + "/".join(parts)))


def js(path, **subs):
    """A Code node's JavaScript: the bot's own file, then the shared helpers."""
    src = open(path, encoding="utf-8").read().rstrip() + "\n" + LIB
    subs = dict({"REPLY_TIME": "within one business day", "REPLY_TIME_FR": "d'ici un jour ouvrable", "STAFF_IN_CHAT": "false"}, **subs)
    for k, v in subs.items():
        if k == "COMPANY" and "{{" not in v and " + " not in v:
            v = v.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')     # a name such as L'Atelier must not end the text it sits in
        src = src.replace("%" + k + "%", v)
    return src


class Flow:
    def __init__(self, name, key):
        self.name, self.key = name, key
        self.nodes, self.conn = [], {}

    def add(self, node):
        assert all(n["name"] != node["name"] for n in self.nodes), "duplicate node name: " + node["name"]
        self.nodes.append(node)
        return node["name"]

    def link(self, src, dst, out=0, kind="main", dst_index=0):
        outs = self.conn.setdefault(src, {}).setdefault(kind, [])
        while len(outs) <= out:
            outs.append([])
        outs[out].append({"node": dst, "type": kind, "index": dst_index})

    def chain(self, *names):
        for a, b in zip(names, names[1:]):
            self.link(a, b)

    def save(self, extra_settings=None):
        names = [n["name"] for n in self.nodes]
        for src, kinds in self.conn.items():
            assert src in names, "unknown source: " + src
            for outs in kinds.values():
                for out in outs:
                    for t in out:
                        assert t["node"] in names, "unknown target: " + t["node"]
        for n in self.nodes:
            kind = n["parameters"].get("nodeCredentialType") or NODE_CRED.get(n["type"])
            if kind and kind in CREDS:
                n["credentials"] = {kind: {"id": CREDS[kind]["id"], "name": CREDS[kind]["name"]}}
        settings = {"executionOrder": "v1", "timezone": TZ}
        settings.update(extra_settings or {})
        wf = {"name": self.name, "nodes": self.nodes, "connections": self.conn, "settings": settings}
        os.makedirs(DIST, exist_ok=True)
        path = os.path.join(DIST, self.key + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(wf, f, indent=2, ensure_ascii=False)
        print("wrote dist/%s.json  %d nodes" % (self.key, len(names)))
        return path


# ------------------------------------------------------------------ positions

def X(i):
    return 240 * i


TOP, UP, MAIN, DOWN, LOW = -180, 80, 260, 440, 620

# ------------------------------------------------------------------ plain nodes


def sticky(name, text, pos, width=420, height=200, color=None):
    p = {"content": text, "height": height, "width": width}
    if color:
        p["color"] = color
    return {"parameters": p, "name": name, "type": "n8n-nodes-base.stickyNote", "typeVersion": 1, "position": pos}


def code(name, source, pos, **extra):
    return dict({"parameters": {"jsCode": source}, "name": name, "type": "n8n-nodes-base.code", "typeVersion": 2, "position": pos}, **extra)


def chat_trigger(name, key, title, subtitle, greeting, pos, placeholder="Type your message…"):
    """n8n's own chat page and widget. Its address is /webhook/<id>/chat on the n8n server."""
    return {
        "parameters": {
            "public": True, "mode": "hostedChat", "authentication": "none",
            "initialMessages": greeting,
            "options": {"title": title, "subtitle": subtitle, "inputPlaceholder": placeholder,
                        "responseMode": "lastNode", "allowedOrigins": "*"},
        },
        "name": name, "type": "@n8n/n8n-nodes-langchain.chatTrigger", "typeVersion": 1.4, "position": pos,
        "webhookId": uid(key, "chat"),
    }


def webhook(name, key, path, pos, method="POST", respond="onReceived", extra_options=None, response_data=None):
    p = {"httpMethod": method, "path": path, "responseMode": respond, "options": extra_options or {}}
    if response_data:
        p["responseData"] = response_data
    return {"parameters": p, "name": name, "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": pos,
            "webhookId": uid(key, path)}


def respond(name, pos, body_expr, code_=200, headers=None):
    p = {"respondWith": "json", "responseBody": body_expr, "options": {"responseCode": code_}}
    if headers:
        p["options"]["responseHeaders"] = {"entries": [{"name": k, "value": v} for k, v in headers.items()]}
    return {"parameters": p, "name": name, "type": "n8n-nodes-base.respondToWebhook", "typeVersion": 1.1, "position": pos}


def respond_text(name, pos, text_expr, code_=200):
    return {"parameters": {"respondWith": "text", "responseBody": text_expr, "options": {"responseCode": code_}},
            "name": name, "type": "n8n-nodes-base.respondToWebhook", "typeVersion": 1.1, "position": pos}


def if_(name, pos, left_expr, op="true", right=None, kind="boolean"):
    cond = {"id": uid(name)[:8], "leftValue": left_expr, "operator": {"type": kind, "operation": op}}
    if right is None:
        cond["operator"]["singleValue"] = True
    else:
        cond["rightValue"] = right
    return {
        "parameters": {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
                                      "conditions": [cond], "combinator": "and"},
                       "looseTypeValidation": True, "options": {}},
        "name": name, "type": "n8n-nodes-base.if", "typeVersion": 2.2, "position": pos,
    }


def switch(name, pos, field_expr, values):
    """One output per (value, label). Anything else falls out of the last output, labelled Otherwise."""
    rules = []
    for i, (value, label) in enumerate(values):
        rules.append({
            "conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
                           "conditions": [{"id": "r%d" % i, "leftValue": field_expr, "rightValue": value,
                                           "operator": {"type": "string", "operation": "equals"}}],
                           "combinator": "and"},
            "renameOutput": True, "outputKey": label,
        })
    return {"parameters": {"rules": {"values": rules}, "options": {"fallbackOutput": "extra", "renameFallbackOutput": "Otherwise"}},
            "name": name, "type": "n8n-nodes-base.switch", "typeVersion": 3.2, "position": pos}


# ------------------------------------------------------------------ data tables (n8n's own tables)

def _table(name):
    return {"__rl": True, "mode": "name", "value": name}


def dt_get(name, table, filters, pos, limit=None, order_desc=False, match="allConditions"):
    """Read rows. filters: [(column, condition, value-or-expression)]. Always passes on, even with no rows."""
    p = {"resource": "row", "operation": "get", "dataTableId": _table(table), "matchType": match,
         "filters": {"conditions": [{"keyName": k, "condition": c, "keyValue": v} for k, c, v in filters]}}
    if limit:
        p["limit"] = limit
    else:
        p["returnAll"] = True
    if order_desc:
        p.update({"orderBy": True, "orderByColumn": "createdAt", "orderByDirection": "DESC"})
    return {"parameters": p, "name": name, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": pos,
            "executeOnce": True, "alwaysOutputData": True, "onError": "continueRegularOutput"}


def _cols(cols):
    return {"mappingMode": "defineBelow", "value": {k: v for k, v in cols}, "matchingColumns": [],
            "schema": [{"id": k, "displayName": k, "required": False, "defaultMatch": False, "display": True,
                        "type": "string", "canBeUsedToMatch": True, "removed": False} for k, _ in cols],
            "attemptToConvertTypes": False, "convertFieldsToString": False}


def dt_insert(name, table, cols, pos, soft=True):
    """Add one row. cols: [(column, expression)]."""
    n = {"parameters": {"resource": "row", "operation": "insert", "dataTableId": _table(table), "columns": _cols(cols), "options": {}},
         "name": name, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": pos, "executeOnce": True}
    if soft:
        n["onError"] = "continueRegularOutput"
    return n


def dt_insert_items(name, table, pos):
    """Add one row per incoming item, taking columns from the item's own fields."""
    return {"parameters": {"resource": "row", "operation": "insert", "dataTableId": _table(table),
                           "columns": {"mappingMode": "autoMapInputData", "value": None, "matchingColumns": [], "schema": []},
                           "options": {}},
            "name": name, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": pos}


def dt_update(name, table, filters, cols, pos, soft=False):
    n = {"parameters": {"resource": "row", "operation": "update", "dataTableId": _table(table), "matchType": "allConditions",
                        "filters": {"conditions": [{"keyName": k, "condition": c, "keyValue": v} for k, c, v in filters]},
                        "columns": _cols(cols), "options": {}},
         "name": name, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": pos, "executeOnce": True,
         "alwaysOutputData": True}
    if soft:
        n["onError"] = "continueRegularOutput"
    return n


def dt_create(name, table, columns, pos):
    return {"parameters": {"resource": "table", "operation": "create", "tableName": table,
                           "columns": {"column": [{"name": c, "type": t} for c, t in columns]},
                           "options": {"createIfNotExists": True}},
            "name": name, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": pos, "executeOnce": True}


def dt_delete(name, table, filters, pos):
    return {"parameters": {"resource": "row", "operation": "deleteRows", "dataTableId": _table(table), "matchType": "allConditions",
                           "filters": {"conditions": [{"keyName": k, "condition": c, "keyValue": v} for k, c, v in filters]},
                           "options": {}},
            "name": name, "type": "n8n-nodes-base.dataTable", "typeVersion": 1.1, "position": pos, "executeOnce": True,
            "alwaysOutputData": True, "onError": "continueRegularOutput"}


# ------------------------------------------------------------------ the model and other calls

def ask_model(name, pos, body_expr="={{ JSON.stringify($json.llm_request) }}"):
    """One call to the model. A failure does not stop the run: the next step sees it and hands over to a person."""
    return {
        "parameters": {"method": "POST", "url": OPENAI + "/chat/completions",
                       "authentication": "predefinedCredentialType", "nodeCredentialType": "openAiApi",
                       "sendBody": True, "specifyBody": "json", "jsonBody": body_expr, "options": {"timeout": 25000}},
        "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos,
        "retryOnFail": True, "maxTries": 2, "waitBetweenTries": 1500, "onError": "continueRegularOutput",
    }


def embed(name, pos, input_expr):
    return {
        "parameters": {"method": "POST", "url": OPENAI + "/embeddings",
                       "authentication": "predefinedCredentialType", "nodeCredentialType": "openAiApi",
                       "sendBody": True, "specifyBody": "json",
                       "jsonBody": "={{ JSON.stringify({ model: '" + EMBED_MODEL + "', input: " + input_expr + " }) }}",
                       "options": {"timeout": 30000}},
        "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos,
        "retryOnFail": True, "maxTries": 2, "waitBetweenTries": 1500, "onError": "continueRegularOutput",
    }


def http(name, pos, method, url, body_expr=None, headers=None, soft=True, cred=None, timeout=20000):
    p = {"method": method, "url": url, "options": {"timeout": timeout}}
    if body_expr is not None:
        p.update({"sendBody": True, "specifyBody": "json", "jsonBody": body_expr})
    if headers:
        p.update({"sendHeaders": True, "headerParameters": {"parameters": [{"name": k, "value": v} for k, v in headers.items()]}})
    if cred:
        p.update({"authentication": "predefinedCredentialType", "nodeCredentialType": cred})
    n = {"parameters": p, "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos}
    if soft:
        n["onError"] = "continueRegularOutput"
    return n


def email_team(name, pos, subject_expr, message_expr):
    """Tell the team by email. If Gmail is not connected the run carries on: the handoff is still in its table."""
    return {
        "parameters": {"sendTo": ALERT_TO, "subject": subject_expr, "emailType": "text", "message": message_expr,
                       "options": {"appendAttribution": False}},
        "name": name, "type": "n8n-nodes-base.gmail", "typeVersion": 2.1, "position": pos,
        "onError": "continueRegularOutput", "executeOnce": True,
    }


# ------------------------------------------------------------------ the conversation spine

TURN_COLS = ["bot", "session_id", "channel", "user_text", "reply", "status", "action", "language", "state", "detail"]

N_READ = "Read the message"
N_CHAT = "Load this chat so far"
N_KB = "Load the knowledge"
N_PLAN = "Work out what to do"
N_ASK = "Ask the model"
N_DECIDE = "Check the answer and decide"
N_NEXT = "What happens next?"
N_HANDOFF = "Record the handoff"
N_MAIL = "Email the team"
N_FINAL = "Choose what to send"
N_SAVE = "Save this turn"
N_SEND = "Send the reply"
N_AI = "Does the AI answer this one?"


# The last line of the team's email: what the bot does in this chat after the handoff.
QUIET_LINE = "The bot stays quiet in this chat until 12 hours after the last message from the customer, or until the Status of its latest row in the sc_turns table is set back to bot."
ANSWERS_LINE = "The bot keeps answering in this chat. Reply to the customer at the contact above."


def conversation(flow, folder, bot, company, lookups=None, actions=None, kb=True, col=1, subs=None, asker=None, staff_in_chat=False):
    """Adds the steps every chat bot here shares, wired in order. Returns the names of the first and last step.

    folder   the bot's folder: read.js, plan.js, decide.js and final.js live there
    lookups  extra steps between "Work out what to do" and the model (order look-up and the like), run in order
    actions  {action name: [steps]} extra branches after the answer is checked; "handoff" is built in
    staff_in_chat  True where the team answers in the same thread (WhatsApp, Instagram): the bot then stays quiet
                   for 12 hours after a handoff. False for a website chat, where the team answers by email.
    """
    subs = dict({"STAFF_IN_CHAT": "true" if staff_in_chat else "false"}, **dict(subs or {}, BOT=bot, COMPANY=company))
    def f(name):
        own = os.path.join(folder, name)
        return js(own if os.path.exists(own) else os.path.join(HERE, "default", name), **subs)
    c = col
    flow.add(code(N_READ, f("read.js"), [X(c), MAIN]))
    flow.add(dt_get(N_CHAT, "sc_turns", [("bot", "eq", bot), ("session_id", "eq", "={{ $('" + N_READ + "').first().json.session_id }}")],
                    [X(c + 1), MAIN], limit=40, order_desc=True))
    flow.chain(N_READ, N_CHAT)
    prev = N_CHAT
    c += 2
    if kb:
        flow.add(dt_get(N_KB, "sc_kb", [("bot", "eq", bot)], [X(c), MAIN]))
        flow.chain(prev, N_KB)
        prev = N_KB
        c += 1
    flow.add(code(N_PLAN, f("plan.js"), [X(c), MAIN]))
    flow.chain(prev, N_PLAN)
    prev = N_PLAN
    c += 1
    for node in (lookups or []):
        node["position"] = [X(c), MAIN]
        flow.add(node)
        flow.chain(prev, node["name"])
        prev = node["name"]
        c += 1
    if lookups:
        # After look-ups, a second planning step writes the model request with the facts found.
        flow.add(code("Write the request for the model", f("compose.js"), [X(c), MAIN]))
        flow.chain(prev, "Write the request for the model")
        prev = "Write the request for the model"
        c += 1
    flow.add(if_(N_AI, [X(c), MAIN], "={{ $json.route === 'ai' }}"))
    flow.chain(prev, N_AI)
    if asker:
        # A bot that uses an AI agent with tools in place of the one model call adds its own steps here.
        ask_name, ask_width = asker(flow, c + 1)
    else:
        ask_name, ask_width = flow.add(ask_model(N_ASK, [X(c + 1), UP])), 1
    flow.add(code(N_DECIDE, f("decide.js"), [X(c + 1 + ask_width), MAIN]))
    flow.link(N_AI, ask_name, 0)
    flow.link(N_AI, N_DECIDE, 1)
    flow.chain(ask_name, N_DECIDE)
    c += 2 + ask_width

    D = "$('" + N_DECIDE + "').first().json"
    R = "$('" + N_READ + "').first().json"
    branches = [("handoff", "Needs a person")] + [(k, v[0]) for k, v in (actions or {}).items()]
    flow.add(switch(N_NEXT, [X(c), MAIN], "={{ $json.action }}", branches))
    flow.chain(N_DECIDE, N_NEXT)
    c += 1
    flow.add(dt_insert(N_HANDOFF, "sc_handoffs", [
        ("bot", bot), ("session_id", "={{ " + R + ".session_id }}"), ("channel", "={{ " + R + ".channel }}"),
        ("reason", "={{ " + D + ".handoff_reason }}"), ("contact", "={{ " + D + ".contact || '' }}"),
        ("summary", "={{ " + D + ".summary || '' }}"), ("transcript", "={{ " + D + ".transcript || '' }}"), ("state", "open"),
    ], [X(c), TOP]))
    # The last line says what the bot does next, from the status decided for this chat.
    # Only where the team answers in the same thread can a chat go quiet, so only there is that sentence written.
    after = "{{ " + (D + ".status === 'with a person' ? '" + QUIET_LINE + "' : " if staff_in_chat else "") + "'" + ANSWERS_LINE + "' }}"
    flow.add(email_team(N_MAIL, [X(c + 1), TOP],
                        "=Needs a person: " + company + " chat ({{ String(" + D + ".handoff_reason || '').replace(/\\s+/g, ' ').slice(0, 120) }})",
                        "=A customer of " + company + " needs a person.\n\nWhy: {{ " + D + ".handoff_reason }}\nHow to reach them: {{ " + D + ".contact || 'not given yet' }}\n{{ " + D + ".summary ? 'Summary: ' + " + D + ".summary + '\\n' : '' }}Channel: {{ " + R + ".channel }}, chat {{ " + R + ".session_id }}\n\nTheir last message:\n\"{{ " + R + ".user_text }}\"\n\nThe chat so far:\n{{ " + D + ".transcript || '(first message)' }}\n\n" + after))
    flow.link(N_NEXT, N_HANDOFF, 0)
    flow.chain(N_HANDOFF, N_MAIL)
    ends = [N_MAIL]
    row = DOWN
    for i, (key, (label, steps)) in enumerate((actions or {}).items()):
        prev_a = None
        for j, node in enumerate(steps):
            node["position"] = [X(c + j), row]
            flow.add(node)
            if prev_a is None:
                flow.link(N_NEXT, node["name"], i + 1)
            else:
                flow.chain(prev_a, node["name"])
            prev_a = node["name"]
        ends.append(prev_a)
        row += 180
    width = max([2] + [len(v[1]) for v in (actions or {}).values()])
    c += width
    flow.add(code(N_FINAL, f("final.js"), [X(c), MAIN]))
    for e in ends:
        flow.chain(e, N_FINAL)
    flow.link(N_NEXT, N_FINAL, len(branches))          # nothing extra to do
    F = "$('" + N_FINAL + "').first().json"
    flow.add(dt_insert(N_SAVE, "sc_turns", [
        ("bot", bot), ("session_id", "={{ " + F + ".session_id }}"), ("channel", "={{ " + F + ".channel }}"),
        ("user_text", "={{ " + F + ".user_text }}"), ("reply", "={{ " + F + ".reply }}"), ("status", "={{ " + F + ".status }}"),
        ("action", "={{ " + F + ".action }}"), ("language", "={{ " + F + ".language }}"),
        ("state", "={{ JSON.stringify(" + F + ".state || {}) }}"), ("detail", "={{ JSON.stringify(" + F + ".detail || {}) }}"),
    ], [X(c + 1), MAIN]))
    flow.chain(N_FINAL, N_SAVE)
    return N_READ, N_SAVE, c + 2


def send_web(flow, after, col):
    """The last step for website chat: n8n's chat shows whatever this step calls `output`."""
    flow.add(code(N_SEND, "// n8n's chat window shows the field called output.\nreturn [{ json: { output: $('" + N_FINAL + "').first().json.reply } }];",
                  [X(col), MAIN]))
    flow.chain(after, N_SEND)
    return N_SEND
