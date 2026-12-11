r"""Write the Green Holiday Grump Cooler Cup release description, template + brand-table links.
usage: python -I write_grump_desc.py ["<dest folder>"]   (default G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Grinch\Release)
Refuses existing files. Prints OK <name> <sha256[:12]> per file."""
import base64, hashlib, os, sys
FILES = {'green_holiday_grump.html': 'PHA+PHN0cm9uZz5HcmVlbiBIb2xpZGF5IEdydW1wIENvb2xlciBDdXA8L3N0cm9uZz48L3A+CjxwPkEgbWluaSBzaWRlbGluZS1jb29sZXIgc3R5bGUgY2FuIGhvbGRlciBmb3IgYSBzdGFuZGFyZCAxMiBveiBjYW4sIHdpdGggYSBtdWx0aWNvbG9yICJTYW50YSBIYXRlcyBZb3UiIGdyZWVuIGhvbGlkYXkgZ3J1bXAgb24gdGhlIGZyb250IGFuZCByZWQgcmlicyBvbiB0aGUgZ3JpcHMuPC9wPgo8cD5JbmNsdWRlcyB0d28gc3dhcHBhYmxlIGhvbGlkYXkgY2FwcywgYSBoYW5kbGUsIHNwaWdvdCBhbmQgcGlucy48L3A+CjxwPlBsYXRlczogY3VwOyB0d28gY2FwczsgaGFuZGxlICsgc3BpZ290OyBwaW5zLjwvcD4KPHA+PHN0cm9uZz5UcnlDYXRjaCBEZXNpZ25zPC9zdHJvbmc+ICYjODIxMjsgRnJvbSBDb2RlIHRvIDNEIE1vZGVsczwvcD4KPHVsPgo8bGk+RXRzeTogPGEgaHJlZj0iaHR0cHM6Ly93d3cuZXRzeS5jb20vc2hvcC9UcnlDYXRjaERlc2lnbnNTaG9wIj5ldHN5LmNvbS9zaG9wL1RyeUNhdGNoRGVzaWduc1Nob3A8L2E+PC9saT4KPGxpPkN1bHRzM0Q6IDxhIGhyZWY9Imh0dHBzOi8vY3VsdHMzZC5jb20vZW4vdXNlcnMvdHJ5Y2F0Y2hkZXNpZ25zIj5jdWx0czNkLmNvbS9lbi91c2Vycy90cnljYXRjaGRlc2lnbnM8L2E+PC9saT4KPGxpPlBhdHJlb246IDxhIGhyZWY9Imh0dHBzOi8vd3d3LnBhdHJlb24uY29tL1RyeUNhdGNoRGVzaWducyI+cGF0cmVvbi5jb20vVHJ5Q2F0Y2hEZXNpZ25zPC9hPjwvbGk+CjxsaT5NYWtlcldvcmxkOiA8YSBocmVmPSJodHRwczovL21ha2Vyd29ybGQuY29tL2VuL0BUcnlDYXRjaERlc2lnbnMiPm1ha2Vyd29ybGQuY29tL2VuL0BUcnlDYXRjaERlc2lnbnM8L2E+PC9saT4KPGxpPkZhY2Vib29rOiA8YSBocmVmPSJodHRwczovL3d3dy5mYWNlYm9vay5jb20vcHJvZmlsZS5waHA/aWQ9NjE1OTU0MDA3NjQxMDAiPmZhY2Vib29rLmNvbS9UcnlDYXRjaERlc2lnbnM8L2E+PC9saT4KPC91bD4K'}
d = sys.argv[1] if len(sys.argv) > 1 else r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Grinch\Release"
os.makedirs(d, exist_ok=True)
for n, b in FILES.items():
    p = os.path.join(d, n)
    if os.path.exists(p): sys.exit(f"REFUSED: {p} exists")
    x = base64.b64decode(b); open(p, "wb").write(x)
    print("OK", n, hashlib.sha256(x).hexdigest()[:12])
