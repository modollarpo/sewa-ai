import os

# 1. Update frontend/nginx.conf
nginx_path = 'frontend/nginx.conf'
with open(nginx_path, 'r', encoding='utf-8') as f:
    nginx_content = f.read()

nginx_target = '''    # ── Manifest ────────────────────────────────────────────
    location = /manifest.json {
        add_header Cache-Control "public, max-age=3600";
        add_header Content-Type "application/manifest+json";
    }'''

nginx_replace = '''    # ── Manifest ────────────────────────────────────────────
    location = /manifest.json {
        add_header Cache-Control "public, max-age=3600";
        add_header Content-Type "application/manifest+json";
    }

    # ── Robots & Sitemap (never fall back to index.html) ────
    location = /robots.txt {
        try_files $uri =404;
        add_header Cache-Control "no-cache, must-revalidate";
        add_header Content-Type "text/plain; charset=utf-8";
    }

    location = /sitemap.xml {
        try_files $uri =404;
        add_header Cache-Control "no-cache, must-revalidate";
        add_header Content-Type "text/xml; charset=utf-8";
    }'''

if nginx_target in nginx_content:
    nginx_content = nginx_content.replace(nginx_target, nginx_replace)
    with open(nginx_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(nginx_content)
    print('Updated frontend/nginx.conf')
else:
    print('Failed to find target in frontend/nginx.conf')

# 2. Update frontend/public/sw.js
sw_path = 'frontend/public/sw.js'
with open(sw_path, 'r', encoding='utf-8') as f:
    sw_content = f.read()

sw_target = '''// Navigate fallback → cached index.html for SPA routes
registerRoute(new NavigationRoute(createHandlerBoundToURL('index.html')));'''

sw_replace = '''// ── Static metadata: bypass Service Worker completely ─────
registerRoute(
  ({ url }) => url.pathname === '/sitemap.xml' || url.pathname === '/robots.txt',
  new NetworkOnly()
);

// Navigate fallback → cached index.html for SPA routes (denylist metadata, static files, and APIs)
registerRoute(
  new NavigationRoute(createHandlerBoundToURL('index.html'), {
    denylist: [
      /^\/sitemap\.xml$/,
      /^\/robots\.txt$/,
      /\.(?:xml|txt|pdf|dcm|json)$/,
      /^\/api\//,
    ],
  })
);'''

if sw_target in sw_content:
    sw_content = sw_content.replace(sw_target, sw_replace)
    with open(sw_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(sw_content)
    print('Updated frontend/public/sw.js')
else:
    print('Failed to find target in frontend/public/sw.js')

# 3. Update frontend/src/App.tsx
app_path = 'frontend/src/App.tsx'
with open(app_path, 'r', encoding='utf-8') as f:
    app_content = f.read()

# Add RawFileViewer component and routes
app_target = '''        {/* Catch-all */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>'''

app_replace = '''        {/* Direct raw static metadata routes */}
        <Route path="/sitemap.xml" element={<RawFileViewer file="/sitemap.xml" />} />
        <Route path="/robots.txt" element={<RawFileViewer file="/robots.txt" />} />

        {/* Catch-all */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>'''

raw_viewer_code = '''
// ── Raw Static File Viewer (Bypasses SPA redirect for sitemap & robots) ─
function RawFileViewer({ file }: { file: string }) {
  const [content, setContent] = useState('');
  useEffect(() => {
    fetch(file)
      .then(res => res.text())
      .then(text => setContent(text))
      .catch(() => setContent(`Unable to load ${file}`));
  }, [file]);

  return (
    <pre style={{
      margin: 0,
      padding: '24px',
      background: '#050F0C',
      color: '#D0ECE6',
      fontFamily: "'IBM Plex Mono', monospace",
      fontSize: '13px',
      lineHeight: '1.5',
      whiteSpace: 'pre-wrap',
      minHeight: '100vh',
    }}>
      {content || `Loading ${file}...`}
    </pre>
  );
}
'''

if app_target in app_content:
    # Insert RawFileViewer before AppShell or Routes
    pos = app_content.find('function AppShell()')
    if pos != -1:
        app_content = app_content[:pos] + raw_viewer_code + '\n' + app_content[pos:]
    app_content = app_content.replace(app_target, app_replace)
    with open(app_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(app_content)
    print('Updated frontend/src/App.tsx')
else:
    # Try CRLF
    app_target_crlf = app_target.replace('\n', '\r\n')
    app_replace_crlf = app_replace.replace('\n', '\r\n')
    pos = app_content.find('function AppShell()')
    if pos != -1:
        app_content = app_content[:pos] + raw_viewer_code.replace('\n', '\r\n') + '\r\n' + app_content[pos:]
    app_content = app_content.replace(app_target_crlf, app_replace_crlf)
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(app_content)
    print('Updated frontend/src/App.tsx with CRLF')
