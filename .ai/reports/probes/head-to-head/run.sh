set -e
export TZ=America/Chicago
for v in v0 v014; do
  mkdir -p /tmp/$v; (cd /w/$v && tar --exclude=./.venv --exclude='./*.egg-info' -cf - .) | tar -C /tmp/$v -xf -
  python -m venv /tmp/venv-$v
done
/tmp/venv-v0/bin/pip install -q --disable-pip-version-check -e '/tmp/v0[test]' > /out/install-v0.log 2>&1
/tmp/venv-v014/bin/pip install -q --disable-pip-version-check -e '/tmp/v014[dev]' > /out/install-v014.log 2>&1
/tmp/venv-v0/bin/pip list 2>/dev/null | grep -iE "aiosqlite|pydantic|pytest" > /out/versions.txt
python /w/h2h.py
