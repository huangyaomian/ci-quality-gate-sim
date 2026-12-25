import json, sys
VERSION = "__VERSION__"
def health():
    return {"status": "ok", "version": VERSION}
def price(item):
    return {"item": item, "price": 9999 if VERSION == "v2" else 100}
if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "health"
    print(json.dumps(health() if cmd == "health" else price("demo")))
