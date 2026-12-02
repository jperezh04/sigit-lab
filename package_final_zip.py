import os
import zipfile

ROOT = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab"
ZIP_OUT = os.path.join(ROOT, "SIGIT_Lab_Entrega_Final_v1.0.0.zip")

TOP_FILES = [
    "SIGIT_Lab_Informe_Final.docx",
    "SIGIT_Lab_Informe_Final.pdf",
    "SIGIT_Lab_Gestion_y_ERS_Final.xlsx",
    "README.md",
    "PRODUCT.md",
    "DESIGN.md",
    "GEMINI.md",
]

SKIP_DIRS = {".pytest_cache", "__pycache__", "data", "classes", "test-classes", "generated-sources", "generated-test-sources", "maven-archiver", "maven-status"}
SKIP_FILES = {"resultados_selenium_g09.txt"}


def add_dir(zf, rel_dir):
    abs_dir = os.path.join(ROOT, rel_dir)
    if not os.path.isdir(abs_dir):
        return 0
    count = 0
    for cur, dirs, files in os.walk(abs_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if fn in SKIP_FILES or fn.endswith(".pyc") or fn.endswith(".original"):
                continue
            full = os.path.join(cur, fn)
            arc = os.path.relpath(full, ROOT)
            zf.write(full, arc)
            count += 1
    return count


def main():
    total = 0
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in TOP_FILES:
            p = os.path.join(ROOT, f)
            if os.path.exists(p):
                zf.write(p, f)
                total += 1
        # Docs G01..G09 + manuales + defectos + dictamen
        total += add_dir(zf, "docs")
        # Trunk codigo fuente, pom, launcher, jacoco, surefire y JAR ejecutable v1.0.0
        for tf in ("trunk/pom.xml", "trunk/run_sigitlab.ps1", "trunk/target/sigit-lab-1.0.0.jar"):
            p = os.path.join(ROOT, tf.replace("/", os.sep))
            if os.path.exists(p):
                zf.write(p, tf)
                total += 1
        total += add_dir(zf, os.path.join("trunk", "src"))
        total += add_dir(zf, os.path.join("trunk", "target", "site", "jacoco"))
        total += add_dir(zf, os.path.join("trunk", "target", "surefire-reports"))
        # SVN dump limpio (315 KB) y script reproducible
        for sf in ("svn_repo_setup/sigitlab_svn_dump_v1.0.0.dump", "svn_repo_setup/build_g05_svn_release.ps1"):
            p = os.path.join(ROOT, sf.replace("/", os.sep))
            if os.path.exists(p):
                zf.write(p, sf)
                total += 1
    size_mb = os.path.getsize(ZIP_OUT) / (1024 * 1024)
    print(f"ZIP_OK={ZIP_OUT} FILES={total} SIZE_MB={size_mb:.2f}")


if __name__ == "__main__":
    main()
