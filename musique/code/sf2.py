"""Lecteur SoundFont 2 minimal : zones, plages de notes et de vélocité, boucles, enveloppe de volume, filtre, panoramique."""
import struct

import numpy as np
from scipy.signal import butter, lfilter

SR = 44100


class SF2:
    def __init__(self, path):
        d = open(path, "rb").read()
        self.d = d
        self.chunks = {}
        self._walk(12, len(d))
        raw = self.chunks["smpl"]
        self.smpl = np.frombuffer(d[raw[0]:raw[0] + raw[1]], dtype="<i2").astype(np.float32) / 32768
        self.phdr = self._recs("phdr", 38, "<20sHHHIII")
        self.pbag = self._recs("pbag", 4, "<HH")
        self.pgen = self._gens("pgen")
        self.inst = self._recs("inst", 22, "<20sH")
        self.ibag = self._recs("ibag", 4, "<HH")
        self.igen = self._gens("igen")
        self.shdr = self._recs("shdr", 46, "<20sIIIIIBbHH")

    def _walk(self, a, b):
        while a < b - 8:
            cid = self.d[a:a + 4].decode("latin1")
            size = struct.unpack("<I", self.d[a + 4:a + 8])[0]
            if cid == "LIST":
                self._walk(a + 12, a + 8 + size)
            else:
                self.chunks[cid] = (a + 8, size)
            a += 8 + size + (size & 1)

    def _recs(self, cid, n, fmt):
        a, size = self.chunks[cid]
        return [struct.unpack(fmt, self.d[a + i * n:a + (i + 1) * n]) for i in range(size // n)]

    def _gens(self, cid):
        a, size = self.chunks[cid]
        out = []
        for i in range(size // 4):
            op = struct.unpack("<H", self.d[a + 4 * i:a + 4 * i + 2])[0]
            raw = self.d[a + 4 * i + 2:a + 4 * i + 4]
            out.append((op, struct.unpack("<h", raw)[0], (raw[0], raw[1])))
        return out

    def _zones(self, bags, gens, b0, b1):
        zones = []
        for z in range(b0, b1):
            g0, g1 = bags[z][0], bags[z + 1][0]
            zd = {}
            for op, val, rng in gens[g0:g1]:
                zd[op] = rng if op in (43, 44) else val
            zones.append(zd)
        return zones

    def preset(self, program, bank=0):
        for i, r in enumerate(self.phdr[:-1]):
            if r[1] == program and r[2] == bank:
                return i
        raise KeyError(program)

    def regions(self, program, key, vel, bank=0):
        """Liste des zones (générateurs fusionnés) qui jouent cette note."""
        pi = self.preset(program, bank)
        pz = self._zones(self.pbag, self.pgen, self.phdr[pi][3], self.phdr[pi + 1][3])
        pglob = pz[0] if pz and 41 not in pz[0] else {}
        out = []
        for z in pz:
            if 41 not in z:
                continue
            kr, vr = z.get(43, pglob.get(43, (0, 127))), z.get(44, pglob.get(44, (0, 127)))
            if not (kr[0] <= key <= kr[1] and vr[0] <= vel <= vr[1]):
                continue
            ii = z[41]
            iz = self._zones(self.ibag, self.igen, self.inst[ii][1], self.inst[ii + 1][1])
            iglob = iz[0] if iz and 53 not in iz[0] else {}
            for w in iz:
                if 53 not in w:
                    continue
                g = dict(iglob)
                g.update(w)
                kr2, vr2 = g.get(43, (0, 127)), g.get(44, (0, 127))
                if not (kr2[0] <= key <= kr2[1] and vr2[0] <= vel <= vr2[1]):
                    continue
                # les générateurs du preset s'ajoutent à ceux de l'instrument
                for op in set(pglob) | set(z):
                    if op in (41, 43, 44, 53, 54, 58, 0, 1, 2, 3, 4, 12, 45, 50):
                        continue
                    g[op] = g.get(op, DEFAULTS.get(op, 0)) + z.get(op, pglob.get(op, 0))
                out.append(g)
        return out


DEFAULTS = {8: 13500, 17: 0, 33: -12000, 34: -12000, 35: -12000, 36: -12000, 37: 0, 38: -12000,
            48: 0, 51: 0, 52: 0, 56: 100}


def tc(v):
    return 2 ** (v / 1200)


def render_note(sf, program, key, vel, dur, bank=0, release_mult=1.0):
    """Rendu stéréo d'une note (durée tenue dur en s, puis relâchement)."""
    regs = sf.regions(program, key, vel, bank)
    if not regs:
        return np.zeros((2, 1))
    outs = []
    for g in regs:
        s = sf.shdr[g[53]]
        _, start, end, ls, le, rate, orig, corr, _, _ = s
        start += g.get(0, 0) + 32768 * g.get(4, 0)
        end += g.get(1, 0) + 32768 * g.get(12, 0)
        ls += g.get(2, 0) + 32768 * g.get(45, 0)
        le += g.get(3, 0) + 32768 * g.get(50, 0)
        root = g.get(58, -1)
        root = orig if root < 0 else root
        scale = g.get(56, 100) / 100
        semis = (key - root) * scale + g.get(51, 0) + (g.get(52, 0) + corr) / 100
        ratio = 2 ** (semis / 12) * rate / SR
        loop = g.get(54, 0) in (1, 3) and le > ls + 8
        rel = tc(g.get(38, DEFAULTS[38])) * release_mult
        rel = min(max(rel, 0.02), 6.0)
        n_out = int((dur + rel) * SR)
        p = ratio * np.arange(n_out)
        L = end - start
        if loop:
            a, b = ls - start, le - start
            over = p >= b
            p[over] = a + np.mod(p[over] - a, b - a)
        else:
            n_out = min(n_out, int((L - 2) / ratio))
            p = p[:n_out]
        i = p.astype(np.int64)
        fr = p - i
        x = sf.smpl[start + i] * (1 - fr) + sf.smpl[start + np.minimum(i + 1, L - 1)] * fr
        t = np.arange(len(x)) / SR
        # enveloppe de volume
        att = tc(g.get(34, DEFAULTS[34]))
        hold = tc(g.get(35, DEFAULTS[35]))
        dec = tc(g.get(36, DEFAULTS[36]))
        sus_db = -min(max(g.get(37, 0), 0), 1440) / 10
        env_db = np.where(t < att + hold, 0.0, np.maximum(sus_db, -100 * (t - att - hold) / max(dec, 1e-3)))
        env = 10 ** (env_db / 20) * np.minimum(1, t / max(att, 0.002))
        off = t > dur
        if off.any():
            lvl = env[np.argmax(off) - 1] if np.argmax(off) > 0 else env[0]
            env[off] = lvl * 10 ** ((-100 * (t[off] - dur) / rel) / 20)
        x = x * env
        k = min(len(x), 384)
        if k > 0:
            x[-k:] *= np.linspace(1, 0, k)
        fc = g.get(8, 13500)
        if fc < 13000:
            f = 8.176 * 2 ** (fc / 1200)
            if f < SR * 0.45:
                b_, a_ = butter(2, f / (SR / 2))
                x = lfilter(b_, a_, x)
        gain = 10 ** (-g.get(48, 0) * 0.4 / 200) * (vel / 127) ** 2
        pan = np.clip(g.get(17, 0) / 500, -1, 1)
        a = (pan + 1) * np.pi / 4
        outs.append(np.vstack([x * np.cos(a), x * np.sin(a)]) * np.sqrt(2) * gain)
    n = max(o.shape[1] for o in outs)
    y = np.zeros((2, n))
    for o in outs:
        y[:, :o.shape[1]] += o
    return y
