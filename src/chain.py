"""A local three-step supply chain (tag, build, package) after Figure 1 of the in-toto paper,
with one function per attack case. Each case returns whether in_toto_verify rejected the chain."""
import contextlib
import os
import shutil
import sys
import tarfile
import tempfile

from securesystemslib.signer import CryptoSigner

from in_toto.models.layout import Inspection, Layout, Step
from in_toto.models.link import FILENAME_FORMAT, Link
from in_toto.models.metadata import Metablock
from in_toto.runlib import record_artifacts_as_dict
from in_toto.verifylib import in_toto_verify

GOOD_SOURCE = b"def add(a, b):\n    return a + b\n"
PAYLOADS = {
    "byte": b"def add(a, b):\n    return a - b\n",
    "append": GOOD_SOURCE + b"import os; os.system('true')\n",
    "empty": b"",
}


class Party:
    def __init__(self):
        self.signer = CryptoSigner.generate_ed25519()
        self.keyid = self.signer.public_key.keyid
        self.pub = dict(self.signer.public_key.to_dict(), keyid=self.keyid)


@contextlib.contextmanager
def chdir(path):
    old = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(old)


def write(root, rel, data):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path) or root, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def record(root, paths):
    present = [p for p in paths if os.path.exists(os.path.join(root, p))]
    return record_artifacts_as_dict(present, base_path=root) if present else {}


def sign_link(link_dir, party, name, materials, products, byproducts=None):
    link = Link(name=name, materials=materials, products=products,
                byproducts=byproducts or {}, command=[], environment={})
    block = Metablock(signed=link)
    block.create_signature(party.signer)
    block.dump(os.path.join(link_dir, FILENAME_FORMAT.format(step_name=name, keyid=party.keyid)))


def make_layout(owner, tag_keys, build_keys, package_keys, build_threshold=1, test_keys=None,
                build_products=None):
    steps = [
        Step(name="tag", pubkeys=tag_keys, threshold=1, expected_materials=[],
             expected_products=[["CREATE", "src/*"], ["DISALLOW", "*"]]),
        Step(name="build", pubkeys=build_keys, threshold=build_threshold,
             expected_materials=[["MATCH", "src/*", "WITH", "PRODUCTS", "FROM", "tag"], ["DISALLOW", "*"]],
             expected_products=build_products or [["CREATE", "build/foo.bin"], ["DISALLOW", "*"]]),
    ]
    package_from = "build"
    if test_keys is not None:
        # Table 1 row 2: a step whose rule is None, so nothing it reports is checked.
        steps.append(Step(name="test", pubkeys=test_keys, threshold=build_threshold,
                          expected_materials=[], expected_products=[]))
    steps.append(Step(name="package", pubkeys=package_keys, threshold=1,
                      expected_materials=[["MATCH", "*", "WITH", "PRODUCTS", "FROM", package_from],
                                          ["DISALLOW", "*"]],
                      expected_products=[["CREATE", "foo.tar.gz"], ["DISALLOW", "*"]]))
    inspection = Inspection(name="receive", run=[sys.executable, "-c", "pass"],
                            expected_materials=[["MATCH", "foo.tar.gz", "WITH", "PRODUCTS", "FROM", "package"],
                                                ["DISALLOW", "*"]],
                            expected_products=[])
    layout = Layout(steps=steps, inspect=[inspection])
    layout.set_relative_expiration(days=30)
    for party in {id(p): p for p in owner["functionaries"]}.values():
        layout.add_functionary_key(party.pub)
    block = Metablock(signed=layout)
    block.create_signature(owner["key"].signer)
    return block


def make_tarball(src_root, rels, out):
    with tarfile.open(out, "w:gz") as tar:
        for rel in sorted(rels):
            tar.add(os.path.join(src_root, rel), arcname=rel)


def verify(layout_block, owner_pub, link_dir, client_dir):
    try:
        with chdir(client_dir):
            in_toto_verify(layout_block, {owner_pub["keyid"]: owner_pub}, link_dir_path=link_dir,
                           persist_inspection_links=False)
    except Exception as exc:  # every in-toto verification failure is an exception
        return {"detected": True, "exception": type(exc).__name__}
    return {"detected": False, "exception": None}


class World:
    """Throwaway keys, a work tree per functionary and a link directory for one case."""

    def __init__(self, root):
        self.root = root
        self.owner = Party()
        self.alice, self.bob, self.dave, self.carl, self.mallory = (Party() for _ in range(5))
        self.links = os.path.join(root, "links")
        self.work = os.path.join(root, "work")
        self.client = os.path.join(root, "client")
        for d in (self.links, self.work, self.client):
            os.makedirs(d)

    def owner_dict(self, extra=()):
        return {"key": self.owner,
                "functionaries": [self.alice, self.bob, self.dave, self.carl, *extra]}


def _honest_chain(w, source=GOOD_SOURCE, tag_files=None):
    tag_files = tag_files or {"src/foo.py": source}
    for rel, data in tag_files.items():
        write(w.work, rel, data)
    sign_link(w.links, w.alice, "tag", {}, record(w.work, list(tag_files)))
    return list(tag_files)


def _build(w, party, src_rels, payload=None, workdir=None, keep=()):
    wd = workdir or w.work
    materials = record(wd, src_rels)
    data = open(os.path.join(wd, "src/foo.py"), "rb").read()
    write(wd, "build/foo.bin", payload if payload is not None else data[::-1])
    products = record(wd, ["build/foo.bin", *keep])
    sign_link(w.links, party, "build", materials, products)
    return materials, products


def _package(w, wd=None, rels=("build/foo.bin",)):
    wd = wd or w.work
    materials = record(wd, list(rels))
    make_tarball(wd, rels, os.path.join(wd, "foo.tar.gz"))
    sign_link(w.links, w.carl, "package", materials, record(wd, ["foo.tar.gz"]))
    shutil.copy(os.path.join(wd, "foo.tar.gz"), os.path.join(w.client, "foo.tar.gz"))


def _layout(w, **kw):
    return make_layout(w.owner_dict(kw.pop("extra", ())), [w.alice.keyid], kw.pop("build_keys", [w.bob.keyid]),
                       [w.carl.keyid], **kw)


# Section 5.1 cases (no key compromise) plus the clean chain.

def case_clean(w):
    src = _honest_chain(w)
    _build(w, w.bob, src)
    _package(w)
    return verify(_layout(w), w.owner.pub, w.links, w.client)


def case_interposition(w):
    src = _honest_chain(w)
    write(w.work, "src/foo.py", PAYLOADS["byte"])
    _build(w, w.bob, src)
    _package(w)
    return verify(_layout(w), w.owner.pub, w.links, w.client)


def case_counterfeit(w):
    src = _honest_chain(w)
    _build(w, w.bob, src)
    _package(w)
    write(w.client, "bad/foo.bin", PAYLOADS["byte"])
    make_tarball(w.client, ["bad/foo.bin"], os.path.join(w.client, "foo.tar.gz"))
    shutil.rmtree(os.path.join(w.client, "bad"))
    return verify(_layout(w), w.owner.pub, w.links, w.client)


def case_missing_step(w):
    src = _honest_chain(w)
    _build(w, w.bob, src)
    os.remove(os.path.join(w.links, FILENAME_FORMAT.format(step_name="build", keyid=w.bob.keyid)))
    _package(w)
    return verify(_layout(w), w.owner.pub, w.links, w.client)


def case_reordered(w):
    _honest_chain(w)
    _package(w, rels=("src/foo.py",))
    src = ["src/foo.py"]
    _build(w, w.bob, src)
    return verify(_layout(w), w.owner.pub, w.links, w.client)


def case_unauthorized_signer(w):
    src = _honest_chain(w)
    _build(w, w.mallory, src)
    _package(w)
    return verify(_layout(w), w.owner.pub, w.links, w.client)


BASELINE_CASES = {
    "clean": case_clean,
    "interposition": case_interposition,
    "counterfeit": case_counterfeit,
    "missing_step": case_missing_step,
    "reordered": case_reordered,
    "unauthorized_signer": case_unauthorized_signer,
}
BASELINE_EXPECTED = {name: name != "clean" for name in BASELINE_CASES}


# Table 1 cases. Arm t1: threshold 1, attacker holds the step key. Arm t2: threshold 2, attacker holds bob, dave is honest.

def _build_keys(w, arm):
    return [w.bob.keyid] if arm == "t1" else [w.bob.keyid, w.dave.keyid]


def _threshold(arm):
    return 1 if arm == "t1" else 2


def _honest_parallel_build(w, src, keep=()):
    wd = os.path.join(w.root, "dave")
    shutil.copytree(w.work, wd)
    _build(w, w.dave, src, workdir=wd, keep=keep)


def row1_under_threshold(w, arm, payload):
    src = _honest_chain(w)
    attacker = w.mallory if arm == "t1" else w.bob
    _build(w, attacker, src, payload=payload)
    if arm == "t2":
        _honest_parallel_build(w, src)
    _package(w)
    return verify(_layout(w, build_keys=_build_keys(w, arm), build_threshold=_threshold(arm)),
                  w.owner.pub, w.links, w.client)


def row2_fake_check(w, arm, payload):
    src = _honest_chain(w, source=payload)
    _build(w, w.bob, src)
    if arm == "t2":
        _honest_parallel_build(w, src)
    keys = [w.bob.keyid] if arm == "t1" else [w.bob.keyid, w.dave.keyid]
    sign_link(w.links, w.bob, "test", {}, {}, {"return-value": 0, "stdout": "ok", "stderr": ""})
    if arm == "t2":
        sign_link(w.links, w.dave, "test", {}, {}, {"return-value": 1, "stdout": "", "stderr": "FAIL"})
    _package(w)
    return verify(_layout(w, build_keys=_build_keys(w, arm), build_threshold=_threshold(arm), test_keys=keys),
                  w.owner.pub, w.links, w.client)


RETENTION_RULES = [["ALLOW", "src/*"], ["DELETE", "src/notes.tmp"], ["CREATE", "build/foo.bin"], ["DISALLOW", "*"]]


def row3_unintended_retention(w, arm, payload):
    files = {"src/foo.py": GOOD_SOURCE, "src/notes.tmp": payload or b"x"}
    src = _honest_chain(w, tag_files=files)
    if arm == "t2":
        _honest_parallel_build(w, src, keep=("src/foo.py",))
    _build(w, w.bob, src, keep=("src/foo.py", "src/notes.tmp"))
    _package(w, rels=("build/foo.bin", "src/foo.py", "src/notes.tmp"))
    return verify(_layout(w, build_keys=_build_keys(w, arm), build_threshold=_threshold(arm),
                          build_products=RETENTION_RULES), w.owner.pub, w.links, w.client)


def row4_product_modification(w, arm, payload):
    src = _honest_chain(w)
    if arm == "t2":
        _honest_parallel_build(w, src)
    _build(w, w.bob, src, payload=payload)
    _package(w)
    return verify(_layout(w, build_keys=_build_keys(w, arm), build_threshold=_threshold(arm)),
                  w.owner.pub, w.links, w.client)


def row5_layout_key(w, arm, payload):
    src = _honest_chain(w)
    if arm == "t2":
        _honest_parallel_build(w, src)
    _build(w, w.mallory, src, payload=payload)
    _package(w)
    forged = make_layout(w.owner_dict((w.mallory,)), [w.alice.keyid], [w.mallory.keyid], [w.carl.keyid])
    return verify(forged, w.owner.pub, w.links, w.client)


TABLE1_ROWS = {
    "row1_under_threshold": row1_under_threshold,
    "row2_fake_check": row2_fake_check,
    "row3_unintended_retention": row3_unintended_retention,
    "row4_product_modification": row4_product_modification,
    "row5_layout_key": row5_layout_key,
}
ARMS = ("t1", "t2")
PREDICTED = {
    ("row1_under_threshold", "t1"): True, ("row1_under_threshold", "t2"): True,
    ("row2_fake_check", "t1"): False, ("row2_fake_check", "t2"): False,
    ("row3_unintended_retention", "t1"): False, ("row3_unintended_retention", "t2"): True,
    ("row4_product_modification", "t1"): False, ("row4_product_modification", "t2"): True,
    ("row5_layout_key", "t1"): False, ("row5_layout_key", "t2"): False,
}


def extension_cohort():
    return [(row, arm, p) for row in TABLE1_ROWS for arm in ARMS for p in PAYLOADS]


def run_in_tmp(fn, *args):
    root = tempfile.mkdtemp(prefix="intoto-case-")
    try:
        return fn(World(root), *args)
    finally:
        shutil.rmtree(root, ignore_errors=True)
