"""Copy entry.png into MAKEFUN_OUTPUT_DIR (stdlib only).

The grader runs with the standard library only, so this file must not
import PIL, numpy or anything outside the standard library. It copies the
pre-rendered entry.png next to this file into the output directory the
grader provides, using a plain copy that keeps mode 0644 readable.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    # Plain copy: no temp file, no rename, so the output keeps mode 0644
    # and stays readable by the grader running as another user.
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)
    return DST


if __name__ == "__main__":
    main()
