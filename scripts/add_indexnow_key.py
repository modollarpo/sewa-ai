# Update sw.js and App.tsx for IndexNow key
with open('frontend/public/sw.js', 'r', encoding='utf-8') as f:
    c = f.read()

target = "({ url }) => url.pathname === '/sitemap.xml' || url.pathname === '/robots.txt'"
replacement = "({ url }) => url.pathname.endsWith('.txt') || url.pathname.endsWith('.xml')"
if target in c:
    c = c.replace(target, replacement)
    with open('frontend/public/sw.js', 'w', encoding='utf-8', newline='\n') as f:
        f.write(c)
    print('Updated sw.js')
else:
    print('sw.js target not found')

with open('frontend/src/App.tsx', 'r', encoding='utf-8') as f:
    app = f.read()

app_target = '<Route path="/robots.txt" element={<RawFileViewer file="/robots.txt" />} />'
app_replacement = '''<Route path="/robots.txt" element={<RawFileViewer file="/robots.txt" />} />
        <Route path="/b06e9c2736ac428b887fe5822691f742.txt" element={<RawFileViewer file="/b06e9c2736ac428b887fe5822691f742.txt" />} />'''

if app_target in app:
    app = app.replace(app_target, app_replacement)
    with open('frontend/src/App.tsx', 'w', encoding='utf-8', newline='\n') as f:
        f.write(app)
    print('Updated App.tsx')
else:
    app_target_crlf = app_target.replace('\n', '\r\n')
    app_replacement_crlf = app_replacement.replace('\n', '\r\n')
    if app_target_crlf in app:
        app = app.replace(app_target_crlf, app_replacement_crlf)
        with open('frontend/src/App.tsx', 'w', encoding='utf-8') as f:
            f.write(app)
        print('Updated App.tsx with CRLF')
    else:
        print('App.tsx target not found')
