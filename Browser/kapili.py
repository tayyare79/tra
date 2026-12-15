"""Keep all runtime scripts inert until the local age and rules flow ends."""
def kapili(html, menu, hafif=False):
    # The UE loader has inline bootstrap code between classic scripts. Keep
    # the original order and fail the build if the engine template changes.
    start = '<body>' if hafif else '<script src="wasm-strings.js"></script>'
    assert html.count(start) == html.count('</body>') == 1
    prefix, runtime = html.split(start)
    runtime, end = runtime.split('</body>')
    if hafif:
        prefix = prefix.replace('<link rel="modulepreload" href="vendor/three.module.min.js">','<link rel="stylesheet" href="../menu.css">') + '<body>'
    else:
        runtime = start + runtime
        hook = '<script src="wasm-gate.js"></script>'
        assert runtime.count(hook) == 1
        runtime = runtime.replace(hook, hook + '\n<script src="menu.js"></script>')
    src = '../giris.js' if hafif else 'giris.js'
    return (prefix + menu + '<template id="oyun">' + runtime +
            '</template><script src="' + src + '"></script></body>' + end)
