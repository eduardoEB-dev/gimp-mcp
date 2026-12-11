import socket, json, sys
code = open(sys.argv[1], encoding='utf-8').read()
s = socket.create_connection(("127.0.0.1", 9876), timeout=120)
s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
buf = b""
while True:
    d = s.recv(65536)
    if not d: break
    buf += d
    try: r = json.loads(buf.decode()); break
    except ValueError: continue
print(json.dumps(r, indent=1)[:6000])
