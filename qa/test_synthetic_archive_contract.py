"""Synthetic-only escrow archive contract; no real source, credential, or signer."""
import hashlib
import io
import pathlib
import re
import stat
import unittest
import zipfile

# Tiny fixed limits and fake digest for the rehearsal, not production parameters.
MAX_ARCHIVE = 8192
MAX_MEMBER = 2048
MAX_FILES = 8
FIXTURE = {"fake-src/README.txt": b"synthetic fixture only\n",
           "fake-src/app.txt": b"synthetic app\n"}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require_archive(data, expected_archive_sha, expected_members):
    """Reject before extraction; no disk writes and no secret or network loading.

    expected pins must come from a separately authenticated intent in a future
    real gate. These synthetic fixtures do not establish that trust.
    """
    if type(data) is not bytes or not 0 < len(data) <= MAX_ARCHIVE:
        raise ValueError("archive size")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_archive_sha) or sha(data) != expected_archive_sha:
        raise ValueError("archive pin")
    if not expected_members or len(expected_members) > MAX_FILES:
        raise ValueError("expected cardinality")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = z.infolist()
        if len(entries) != len(expected_members) or len(entries) > MAX_FILES:
            raise ValueError("cardinality")
        seen = set()
        for e in entries:
            name = e.filename
            if (not re.fullmatch(r"fake-src/[A-Za-z0-9_.-]+", name)
                or pathlib.PurePosixPath(name).name in {".", ".."}
                or name.casefold() in seen
                or e.is_dir()
                or stat.S_IFMT(e.external_attr >> 16) not in {0, stat.S_IFREG}
                or e.flag_bits & 1
                or e.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}
                or not 0 < e.file_size <= MAX_MEMBER
                or name not in expected_members):
                raise ValueError("member")
            seen.add(name.casefold())
            # Read at most the hard member limit, irrespective of header claims.
            with z.open(e) as f:
                raw = f.read(MAX_MEMBER + 1)
                if len(raw) != e.file_size or sha(raw) != expected_members[name]:
                    raise ValueError("member pin")
    return True

def archive(items, compression=zipfile.ZIP_STORED):
    f = io.BytesIO()
    with zipfile.ZipFile(f, "w", compression) as z:
        for name, value in items:
            z.writestr(name, value)
    return f.getvalue()

PINS = {k: sha(v) for k,v in FIXTURE.items()}

class SyntheticContract(unittest.TestCase):
    def valid(self, items):
        data = archive(items)
        return require_archive(data, sha(data), PINS)

    def test_good(self):
        self.assertTrue(self.valid(list(FIXTURE.items())))
    def test_archive_digest(self):
        data=archive(FIXTURE.items())
        with self.assertRaises(ValueError): require_archive(data,"0"*64,PINS)
    def test_missing_member(self):
        with self.assertRaises(ValueError): self.valid(list(FIXTURE.items())[:1])
    def test_extra_member(self):
        with self.assertRaises(ValueError): self.valid([*FIXTURE.items(),("fake-src/extra.txt",b"x")])
    def test_mutation(self):
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],("fake-src/app.txt",b"x")])
    def test_absolute_path(self):
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],("/app.txt",b"x")])
    def test_traversal(self):
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],("fake-src/../app.txt",b"x")])
    def test_backslash(self):
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],("fake-src\\app.txt",b"x")])
    def test_case_alias(self):
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],("fake-src/readme.txt",b"x")])
    def test_oversize_member(self):
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],("fake-src/app.txt",b"x"*(MAX_MEMBER+1))])
    def test_symlink(self):
        e=zipfile.ZipInfo("fake-src/app.txt")
        e.create_system=3
        e.external_attr=(stat.S_IFLNK|0o777)<<16
        with self.assertRaises(ValueError): self.valid([*list(FIXTURE.items())[:1],(e,b"link")])
    def test_oversize_archive(self):
        with self.assertRaises(ValueError): require_archive(b"x"*(MAX_ARCHIVE+1),"0"*64,PINS)

if __name__ == "__main__":
    unittest.main()
