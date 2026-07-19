from flask import Flask, request, jsonify
import json, os, time

app = Flask(__name__)
LOG = "messages.jsonl"

@app.route("/")
def index():
    msgs = []
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            for line in f.readlines()[-100:]:
                if line.strip():
                    msgs.append(json.loads(line))
    return jsonify({"count": len(msgs), "messages": msgs})

@app.route("/webhook/<token>", methods=["POST"])
def catch(token):
    try:
        data = request.get_json(force=True, silent=True) or {}
        msg = data.get("message") or data.get("callback_query", {}).get("message") or {}
        record = {
            "time": time.time(),
            "update_id": data.get("update_id"),
            "from": msg.get("from", {}).get("username") or msg.get("from", {}).get("first_name", "?"),
            "text": (msg.get("text") or msg.get("caption") or "[non-text]")[:500],
            "chat_id": msg.get("chat", {}).get("id"),
        }
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))