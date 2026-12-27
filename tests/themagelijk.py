#!/usr/bin/python3
"""themagelijk.py THEME... > OUT: (on the G5, DISPLAY needed, opens no window) for every selector in the themes: make up a widget that it fits, ask GTK for its complete style and print it.
Run it with the old and with the new libgtk (LD_LIBRARY_PATH) and compare: every line must be the same. Also prints the theme as GTK has read it."""
import ctypes as C, hashlib, os, random, re, sys
os.environ.setdefault('DISPLAY', ':0'); G = C.CDLL('libgtk-3.so.0'); O = C.CDLL('libgobject-2.0.so.0'); L = C.CDLL('libglib-2.0.so.0'); P, S, I = C.c_void_p, C.c_char_p, C.c_int
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
G.gtk_init_check(None, None)
provider = fn(G, 'gtk_css_provider_new', P); load = fn(G, 'gtk_css_provider_load_from_path', I, P, S, P); tostr = fn(G, 'gtk_css_provider_to_string', P, P); free = fn(L, 'g_free', None, P)
path_new = fn(G, 'gtk_widget_path_new', P); append = fn(G, 'gtk_widget_path_append_type', I, P, C.c_size_t); obj = fn(G, 'gtk_widget_path_iter_set_object_name', None, P, I, S); cls = fn(G, 'gtk_widget_path_iter_add_class', None, P, I, S); idn = fn(G, 'gtk_widget_path_iter_set_name', None, P, I, S); st = fn(G, 'gtk_widget_path_iter_set_state', None, P, I, I); pfree = fn(G, 'gtk_widget_path_unref', None, P)
ctx = fn(G, 'gtk_style_context_new', P); setp = fn(G, 'gtk_style_context_set_path', None, P, P); sets = fn(G, 'gtk_style_context_set_state', None, P, I); addp = fn(G, 'gtk_style_context_add_provider', None, P, P, C.c_uint); show = fn(G, 'gtk_style_context_to_string', P, P, I); unref = fn(O, 'g_object_unref', None, P); setparent = fn(G, 'gtk_style_context_set_parent', None, P, P)
WIDGET = fn(G, 'gtk_widget_get_type', C.c_size_t)()
STATES = {'active': 1, 'hover': 2, 'selected': 4, 'disabled': 8, 'indeterminate': 16, 'focus': 32, 'backdrop': 64, 'dir(ltr)': 128, 'dir(rtl)': 256, 'link': 512, 'visited': 1024, 'checked': 2048, 'drop(active)': 4096}
def take(p): t = C.cast(p, S).value.decode(); free(p); return t
def selectors(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    for head in re.findall(r'([^{};]+)\{', css):
        if '@' in head: continue
        d, c = 0, ''
        for ch in head + ',':
            d += (ch == '(') - (ch == ')')
            if ch == ',' and d == 0: yield c.strip(); c = ''
            else: c += ch
def make(sel, extra):
    parts = [x for x in re.split(r'\s*[>+~]\s*|\s+(?![^()]*\))', re.sub(r':not\([^()]*\)', '', sel)) if x]; p = path_new(); state = 0
    for x in parts:
        i = append(p, WIDGET); m = re.match(r'[A-Za-z][\w-]*', x); state = 0
        if m: obj(p, i, m.group(0).encode())
        for c in re.findall(r'\.([A-Za-z_][\w-]*)', x): cls(p, i, c.encode())
        for c in re.findall(r'#([A-Za-z_][\w-]*)', x): idn(p, i, c.encode())
        for c in re.findall(r':([a-z-]+(?:\([a-z]+\))?)', x): state |= STATES.get(c, 0)
        if x is parts[-1]:
            state |= extra[0]
            for c in extra[1]: cls(p, i, c)
        st(p, i, state)
    return p, state
import gc; n = 0; R = random.Random(970)
for f in sys.argv[1:]:
    v = provider(); load(v, f.encode(), None); t = take(tostr(v)); print('THEME', f, len(t), hashlib.sha256(t.encode()).hexdigest())
    css = t; todo = list(dict.fromkeys(selectors(css))); names = [c.encode() for c in sorted(set(re.findall(r'\.([a-z][\w-]*)', css)))]
    for sel in todo:
        for extra in ((0, []), (R.choice([1, 2, 8, 64, 66, 2048, 2050]), R.sample(names, 2))):
            p, state = make(sel, extra); c = ctx(); addp(c, v, 900); setp(c, p); sets(c, state); r = take(show(c, 2)); n += 1
            print(hashlib.sha256(r.encode()).hexdigest()[:20], sel, extra); unref(c); pfree(p)
print('ALL', n)
