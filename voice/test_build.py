"""Pacing and listener-check rules of voice/build.py, with the engine, Whisper, ffmpeg and the audio
libraries stubbed (no model loads, stdlib only): python3 -m unittest voice/test_build.py"""
import importlib.util, pathlib, sys, types, unittest
from unittest import mock

# Tiny stand-ins: audio is a plain list of floats, so no numpy is needed.
np = types.SimpleNamespace(float32=float, asarray=lambda x, dtype=None: list(x), zeros=lambda n, dtype=None: [0.0] * n,
                           concatenate=lambda xs: [v for x in xs for v in x])
state = {}   # what the stubbed engine last said, the audio last written, and how Whisper should hear it
sf = types.SimpleNamespace(write=lambda f, y, rate: state.__setitem__("written", y))
librosa = types.SimpleNamespace(effects=types.SimpleNamespace(trim=lambda y, top_db=0: (y, None)))


def transcribe(path, **kw):
    words = state["hear"](state["said"][-1], len(state["said"]))
    return {"segments": [{"words": [{"word": w, "start": 0.3 * i, "end": 0.3 * i + 0.2} for i, w in enumerate(words)]}]}


mods = {"numpy": np, "soundfile": sf, "librosa": librosa, "mlx_whisper": types.SimpleNamespace(transcribe=transcribe)}
with mock.patch.dict(sys.modules, mods):
    spec = importlib.util.spec_from_file_location("build", pathlib.Path(__file__).with_name("build.py"))
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)


class Engine:
    rate = 1000

    def say(self, text):
        state["said"].append(text)
        return [0.1] * 2000


def faithful(text, take):
    return text.split()


def run(hear, fn, *a):
    state.update(said=[], hear=hear)
    with mock.patch.object(build, "np", np), mock.patch.object(build, "sf", sf), mock.patch.object(build, "librosa", librosa), \
         mock.patch.object(build.mlx_whisper, "transcribe", transcribe, create=True), mock.patch.object(build.subprocess, "run"):
        return fn(Engine(), *a)


def silences(y):
    runs, n = [], 0
    for v in y + [1]:
        if v == 0.0:
            n += 1
        elif n:
            runs, n = runs + [n], 0
    return runs


class Pacing(unittest.TestCase):
    def test_pauses_after_name_tip_and_each_sentence(self):
        run(faithful, build.clip, ["Profáze", "Chromozomy se kondenzují", "Jedna věta. Druhá věta. Třetí věta."], pathlib.Path("x.m4a"))
        # name and tip are spoken together; then one synthesis per description sentence
        self.assertEqual(state["said"], ["Profáze. Chromozomy se kondenzují.", "Jedna věta.", "Druhá věta.", "Třetí věta."])
        p = build.PAUSE
        self.assertEqual(silences(state["written"]), [int(1000 * p[k]) for k in ("name", "tip", "sentence", "sentence", "end")])


class Check(unittest.TestCase):
    def test_under_85_percent_is_synthesised_again(self):
        poor = lambda text, take: text.split()[:-1] if take < 3 else text.split()   # takes 1 and 2 drop the last word
        _, _, hit = run(poor, build.sentence, ["aaaa", "bbbb", "cccc", "dddd", "eeee"])
        self.assertEqual(len(state["said"]), 3)
        self.assertEqual(hit, 1.0)

    def test_best_take_between_75_and_85_is_kept_after_five_tries(self):
        _, _, hit = run(lambda text, take: text.split()[:-1], build.sentence, ["aaaa", "bbbb", "cccc", "dddd", "eeee"])
        self.assertEqual(len(state["said"]), 5)
        self.assertAlmostEqual(hit, 0.8)

    def test_build_fails_when_no_take_reaches_75_percent(self):
        with self.assertRaises(SystemExit):
            run(lambda text, take: ["zzzz"], build.sentence, ["aaaa", "bbbb", "cccc", "dddd", "eeee"])
        self.assertEqual(len(state["said"]), 5)


if __name__ == "__main__":
    unittest.main()
