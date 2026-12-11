r"""Write the Holiday Beagle Cooler Cup release description, template + brand-table links.
usage: python -I write_beagle_desc.py ["<dest folder>"]   (default G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Snoopy\Release)
Refuses existing files. Prints OK <name> <sha256[:12]> per file."""
import base64, hashlib, os, sys
FILES = {'holiday_beagle.html': 'PHA+PHN0cm9uZz5Ib2xpZGF5IEJlYWdsZSBDb29sZXIgQ3VwPC9zdHJvbmc+PC9wPgo8cD5BIG1pbmkgc2lkZWxpbmUtY29vbGVyIHN0eWxlIGNhbiBob2xkZXIgZm9yIGEgc3RhbmRhcmQgMTIgb3ogY2FuLCBmZWF0dXJpbmcgYSBiZWFnbGUgaW4gYSBncmVlbiBob2xpZGF5IHN1aXQgd2l0aCByZWQgYW5kIGdyZWVuIGNhbmR5LWNhbmUgcmlicy48L3A+CjxwPlR3byBmcm9udCBkZXNpZ25zOiAiTWVycnkgQ2hyaXN0bWFzIiBhbmQgIk1lcnJ5IFgtTWFzIiwgZWFjaCBpbiBhIHN0YW5kYXJkIGFuZCBhIDUtY29sb3IgdmVyc2lvbi4gUmVkIGNhcCB3aXRoIGEgYmxhY2sgcGF3IHByaW50LjwvcD4KPHA+UGxhdGVzOiBib3RoIGN1cCBkZXNpZ25zIChzdGFuZGFyZCBhbmQgNS1jb2xvciksIHBhdyBjYXAgKyBwaW5zICsgc3BpZ290LCBoYW5kbGUuPC9wPgo8cD48c3Ryb25nPlRyeUNhdGNoIERlc2lnbnM8L3N0cm9uZz4gJiM4MjEyOyBGcm9tIENvZGUgdG8gM0QgTW9kZWxzPC9wPgo8dWw+CjxsaT5FdHN5OiA8YSBocmVmPSJodHRwczovL3d3dy5ldHN5LmNvbS9zaG9wL1RyeUNhdGNoRGVzaWduc1Nob3AiPmV0c3kuY29tL3Nob3AvVHJ5Q2F0Y2hEZXNpZ25zU2hvcDwvYT48L2xpPgo8bGk+Q3VsdHMzRDogPGEgaHJlZj0iaHR0cHM6Ly9jdWx0czNkLmNvbS9lbi91c2Vycy90cnljYXRjaGRlc2lnbnMiPmN1bHRzM2QuY29tL2VuL3VzZXJzL3RyeWNhdGNoZGVzaWduczwvYT48L2xpPgo8bGk+UGF0cmVvbjogPGEgaHJlZj0iaHR0cHM6Ly93d3cucGF0cmVvbi5jb20vVHJ5Q2F0Y2hEZXNpZ25zIj5wYXRyZW9uLmNvbS9UcnlDYXRjaERlc2lnbnM8L2E+PC9saT4KPGxpPk1ha2VyV29ybGQ6IDxhIGhyZWY9Imh0dHBzOi8vbWFrZXJ3b3JsZC5jb20vZW4vQFRyeUNhdGNoRGVzaWducyI+bWFrZXJ3b3JsZC5jb20vZW4vQFRyeUNhdGNoRGVzaWduczwvYT48L2xpPgo8bGk+RmFjZWJvb2s6IDxhIGhyZWY9Imh0dHBzOi8vd3d3LmZhY2Vib29rLmNvbS9wcm9maWxlLnBocD9pZD02MTU5NTQwMDc2NDEwMCI+ZmFjZWJvb2suY29tL1RyeUNhdGNoRGVzaWduczwvYT48L2xpPgo8L3VsPgo='}
d = sys.argv[1] if len(sys.argv) > 1 else r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Snoopy\Release"
os.makedirs(d, exist_ok=True)
for n, b in FILES.items():
    p = os.path.join(d, n)
    if os.path.exists(p): sys.exit(f"REFUSED: {p} exists")
    x = base64.b64decode(b); open(p, "wb").write(x)
    print("OK", n, hashlib.sha256(x).hexdigest()[:12])
