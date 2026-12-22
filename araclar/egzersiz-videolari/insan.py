"""3 boyutlu insan modelini yükler, vücut tipini ayarlar ve iskeletle hareket ettirir.
Model verisi: MakeHuman (CC0, serbest kullanım), ara3d-data 1.4.0 npm paketinden okunur."""
import gzip, json, struct
import numpy as np

class Paket:
    def __init__(s, yol):
        b = gzip.open(yol).read(); n = struct.unpack("<I", b[4:8])[0]
        h = json.loads(b[8:8 + n]); s.meta = h["meta"]; bas = (8 + n + 3) // 4 * 4
        tur = dict(Uint32Array="<u4", Uint16Array="<u2", Uint8Array="u1", Float32Array="<f4", Int16Array="<i2")
        for a in h["arrays"]: setattr(s, a["name"], np.frombuffer(b, tur[a["type"]], a["length"], bas + a["offset"]))

def eksen(e, derece):
    a = np.radians(derece); c, s = np.cos(a), np.sin(a); x, y, z = np.asarray(e, float) / np.linalg.norm(e)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def birim(v): return v / np.linalg.norm(v)
def cerceve(yon, yan):                      # yön + yan vektörden dönüş çerçevesi
    x = birim(yon); y = birim(yan - x * (yan @ x)); return np.stack([x, y, np.cross(x, y)], 1)

class Parca:
    """Ekrana çizilecek tek ağ (vücut, tişört, saç...). bol=True ise yüzeyi bir kez Catmull-Clark ile
    böler; az noktalı giysi ağında dirsek ve omuz çizgileri köşeli kalmaz."""
    def __init__(s, ad, pos, W, yuzler, uvyuz, uv, bol=False):
        s.ad, s.pos, s.W, s.bol = ad, pos, W, bol
        F, U = [], []
        for f, u in zip(yuzler, uvyuz):      # üçgenler verideki dörtgenlerde aynı nokta iki kez yazılarak tutulur; tekrarı at
            t = [j for j in range(len(f)) if f[j] != f[j - 1]]
            if len(t) > 2: F.append([int(f[j]) for j in t]); U.append([int(u[j]) for j in t])
        if bol:
            N = len(pos); kn = {}; s.yn = np.array([len(f) for f in F]); s.yv = np.concatenate(F); s.yf = np.repeat(np.arange(len(F)), s.yn)
            uvl = [uv]; uk = {}; Y, YU = [], []; say = [len(uv)]
            def uvo(ix):
                k = tuple(sorted(ix))
                if k not in uk: uk[k] = say[0]; say[0] += 1; uvl.append(uv[list(ix)].mean(0)[None])
                return uk[k]
            for i, (f, u) in enumerate(zip(F, U)):
                n = len(f); e = [kn.setdefault((min(f[j], f[(j + 1) % n]), max(f[j], f[(j + 1) % n])), len(kn)) for j in range(n)]
                eu = [uvo((u[j], u[(j + 1) % n])) for j in range(n)]; ou = uvo(u) if n > 2 else 0
                for j in range(n): Y.append([f[j], (e[j], 0), (i, 1), (e[j - 1], 0)]); YU.append([u[j], eu[j], ou, eu[j - 1]])
            E = len(kn); s.k = np.array(list(kn)); s.ky = np.zeros(E, int); s.kf = []
            for i, f in enumerate(F):
                for j in range(len(f)): a, b = f[j], f[(j + 1) % len(f)]; m = kn[(min(a, b), max(a, b))]; s.ky[m] += 1; s.kf.append((m, i))
            s.kf = np.array(s.kf); s.N = N
            F = [[y[0], N + y[1][0], N + E + y[2][0], N + y[3][0]] for y in Y]; U = YU; uv = np.concatenate(uvl)
        T, Q = [], []
        for f, u in zip(F, U):
            for i in range(1, len(f) - 1): T += [f[0], f[i], f[i + 1]]; Q += [u[0], u[i], u[i + 1]]
        s.T = np.array(T); tek, ters = np.unique(np.stack([s.T, np.array(Q)], 1), axis=0, return_inverse=True)
        s.kay, s.uv, s.ind = tek[:, 0], uv[tek[:, 1]], ters.reshape(-1)
    def yuzey(s, p):
        if not s.bol: return p
        top = lambda ix, d, n: np.stack([np.bincount(ix, d[:, i], n) for i in range(3)], 1)
        fp = top(s.yf, p[s.yv], len(s.yn)) / s.yn[:, None]; orta = (p[s.k[:, 0]] + p[s.k[:, 1]]) / 2; ic = s.ky == 2
        ep = np.where(ic[:, None], (orta + top(s.kf[:, 0], fp[s.kf[:, 1]], len(s.k)) / np.maximum(s.ky, 1)[:, None]) / 2, orta)
        n = np.bincount(s.yv, minlength=s.N)[:, None]; n1 = np.maximum(n, 1); F = top(s.yv, fp[s.yf], s.N) / n1
        uc = s.k.reshape(-1); eo = np.repeat(orta, 2, 0); en = np.maximum(np.bincount(uc, minlength=s.N), 1)[:, None]; R = top(uc, eo, s.N) / en
        ken = ~ic; ku = s.k[ken].reshape(-1); kn = np.bincount(ku, minlength=s.N)[:, None]; K = top(ku, np.repeat(orta[ken], 2, 0), s.N)
        vp = np.where(kn > 0, (K / np.maximum(kn, 1) + p) / 2, (F + 2 * R + (n - 3) * p) / n1); vp = np.where(n > 0, vp, p)
        return np.concatenate([vp, ep, fp])
    def normal(s, p):
        t = s.T.reshape(-1, 3); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        N = np.stack([sum(np.bincount(t[:, i], n[:, e], len(p)) for i in range(3)) for e in range(3)], 1)
        return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

class Insan:
    def __init__(s, veri, hedefler, giysiler):
        b = Paket(f"{veri}/base.pack"); t = Paket(f"{veri}/targets.pack"); v = b.positions.reshape(-1, 3).astype(float).copy()
        for ad, g in hedefler.items():
            o, n, olc = t.meta["targets"][ad]; k = slice(o, o + n)
            d = np.stack([(getattr(t, e + "lo")[k].astype("u2") | getattr(t, e + "hi")[k].astype("u2") << 8).astype("i2") for e in "xyz"], 1)
            d = (np.cumsum(d.astype(int), 0) + 32768) % 65536 - 32768   # değerler de bir öncekinden fark olarak saklı
            np.add.at(v, np.cumsum(t.idx[k].astype(int)), d * olc * g)   # sıra numaraları fark olarak saklı
        v *= 16.7 / np.ptp(v[:13380, 1]); v[:, 1] += .49 - v[np.array(b.meta["joints"]["upperleg01.L____head"])].mean(0)[1]  # boy 167 cm, kalça sabit yükseklikte
        s.v = v; s.kemik = b.meta["bones"]; s.no = {k["name"]: i for i, k in enumerate(s.kemik)}
        ek = {j: v[np.array(i)].mean(0) for j, i in b.meta["joints"].items()}
        s.bas = {k["name"]: ek[k["head"]] for k in s.kemik}; s.uc = {k["name"]: ek[k["tail"]] for k in s.kemik}
        s.ata = {k["name"]: k["parent"] for k in s.kemik}
        W = np.zeros((len(v), len(s.kemik)), "f4")
        np.add.at(W, (np.repeat(np.arange(len(v)), np.diff(b.wOff.astype(int))), b.wBone), b.wVal); s.W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
        s.parca = []; gizli = np.zeros(len(v), bool)
        for ad, dosya in giysiler.items():
            p = Paket(f"{veri}/proxies/{dosya}.pack"); r = p.refs.reshape(-1, 3); w = p.weights.reshape(-1, 3)
            olc = np.array([abs(v[a, i] - v[c, i]) / d for i, (a, c, d) in enumerate(p.meta["scale"])])
            P = (v[r] * w[..., None]).sum(1) + p.offsets.reshape(-1, 3) * olc
            Wp = np.maximum((s.W[r] * w[..., None]).sum(1), 0); Wp /= np.maximum(Wp.sum(1, keepdims=True), 1e-9)
            kes = np.cumsum(p.faceSizes.astype(int))[:-1]
            s.parca.append(Parca(ad, P, Wp, np.split(p.faceVerts, kes), np.split(p.faceUVs, kes), p.uvs.reshape(-1, 2), ad in ("kiyafet", "ayakkabi")))
            gizli[p.deleteVerts] = True
        F = b.faceVerts.reshape(-1, 4); U = b.faceUVs.reshape(-1, 4); ac = ~gizli[F].all(1)
        s.parca.insert(0, Parca("ten", v, s.W, F[ac], U[ac], b.uvs.reshape(-1, 2), True))
        # Giysinin altında kalan deri biraz içeri alınır ki hareket ederken kumaştan dışarı taşmasın
        ten = s.parca[0]; q = Parca("", v, None, F, U, b.uvs.reshape(-1, 2)); N = q.normal(v)
        g = next(p for p in s.parca if p.ad == "kiyafet").pos; ten.pos = v.copy()
        for i in range(0, 13380, 1000):
            j = slice(i, min(i + 1000, 13380)); uz = np.sqrt(((v[j, None] - g[None]) ** 2).sum(-1)).min(1); ten.pos[j] -= N[j] * (.09 * (uz < .3))[:, None]
        s.sira = []                          # ata kemik önce gelecek şekilde sırala
        while len(s.sira) < len(s.kemik):
            for k in s.ata:
                if k not in s.sira and (s.ata[k] is None or s.ata[k] in s.sira): s.sira.append(k)

    def poz(s, donus, kok=(0, 0, 0)):
        """donus: {kemik: dünya eksenlerinde 3x3 dönüş}. Yazılmayan kemik atasıyla birlikte döner."""
        R, P = {}, {}
        for k in s.sira:
            a = s.ata[k]; R[k] = donus[k] if k in donus else (R[a] if a else np.eye(3))
            P[k] = s.bas[k] + kok if a is None else P[a] + R[a] @ (s.bas[k] - s.bas[a])
        s.R, s.P = R, P
        s.Mr = np.stack([R[k["name"]] for k in s.kemik]); s.Mt = np.stack([P[k["name"]] - R[k["name"]] @ s.bas[k["name"]] for k in s.kemik])
    def giydir(s, p, W): return np.einsum("vij,vj->vi", np.einsum("vb,bij->vij", W, s.Mr), p) + W @ s.Mt

    def kol_ik(s, d, y, hedef, dirsek_yon):
        """Eli 'hedef'e götürür; dirsek 'dirsek_yon' tarafına bükülür. y: 'L' ya da 'R'."""
        a, b, c = (s.bas[f"{k}.{y}"] for k in ("upperarm01", "lowerarm01", "wrist"))
        l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); omuz = s.P[f"upperarm01.{y}"]
        u = hedef - omuz; m = min(np.linalg.norm(u), (l1 + l2) * .999); u = birim(u)
        kos = (l1 * l1 + m * m - l2 * l2) / (2 * l1 * m); q = birim(dirsek_yon - u * (dirsek_yon @ u))
        dirsek = omuz + u * l1 * kos + q * l1 * np.sqrt(1 - kos * kos); el = omuz + u * m
        # dirseğin bükülme ekseni dinlenme pozundaki eksenle eşlenir, böylece kol burulmaz
        n0 = np.cross(b - a, c - b); n1 = np.cross(dirsek - omuz, el - dirsek)
        Ru = cerceve(dirsek - omuz, n1) @ cerceve(b - a, n0).T; Rf = cerceve(el - dirsek, n1) @ cerceve(c - b, n0).T
        for k in ("upperarm01", "upperarm02"): d[f"{k}.{y}"] = Ru
        for k in ("lowerarm01", "lowerarm02"): d[f"{k}.{y}"] = Rf
        return el, Rf
