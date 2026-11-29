import json, urllib.request, time
qs = ["Сколько ног у паука?", "Почему кошки мурлычут?", "Что делает солнце?"]
for q in qs:
    body = json.dumps({"model": "qwen3:1.7b", "prompt": q + " Отвечай коротко, по-русски, для ребёнка.", "think": False, "stream": False, "keep_alive": "30m"}).encode()
    t = time.time()
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate", body)))
    print(q, "->", r["response"], "(%.1fs)" % (time.time() - t))
