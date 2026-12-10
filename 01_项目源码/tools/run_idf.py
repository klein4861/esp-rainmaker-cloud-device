import os, sys, subprocess
# The activated tool PATH does not propagate to child processes from the
# PowerShell shell in this environment, so re-apply it before running idf.py.
full_path = os.environ.get("IDF_FULL_PATH")
if full_path:
    os.environ["PATH"] = full_path
idf_path = os.environ.get("IDF_PATH")
if not idf_path:
    print("ERROR: IDF_PATH is not set", file=sys.stderr)
    sys.exit(2)
script = os.path.join(idf_path, "tools", "idf.py")
proc = subprocess.run([sys.executable, script] + sys.argv[1:], env=os.environ)
sys.exit(proc.returncode)
