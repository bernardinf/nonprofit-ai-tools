"""The data tables every bot shares (n8n's own Data tables). The set-up workflow creates them.

A bot's own tables (orders, accounts, tickets...) are declared in its bot.py as TABLES. In a client build those
stand in for the client's systems; each bot's README says which real system replaces which table.
"""

S, N, B = "string", "number", "boolean"

SHARED = {
    # Shared by every bot
    "sc_turns": [("bot", S), ("session_id", S), ("channel", S), ("user_text", S), ("reply", S), ("status", S),
                 ("action", S), ("language", S), ("state", S), ("detail", S)],
    "sc_handoffs": [("bot", S), ("session_id", S), ("channel", S), ("reason", S), ("contact", S), ("summary", S),
                    ("transcript", S), ("state", S)],
    "sc_kb": [("bot", S), ("article_id", S), ("title", S), ("body", S), ("url", S), ("lang", S), ("audience", S)],
    "sc_outbox": [("bot", S), ("channel", S), ("recipient", S), ("body", S), ("sent", S), ("detail", S)],
    "sc_seen": [("bot", S), ("message_id", S)],
}

