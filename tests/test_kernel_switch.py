# SPDX-License-Identifier: GPL-3.0-or-later
"""slate-setup-kernel: the new system switches to the Slate kernel at the end
of the install.

With Secure Boot on, slate-kernel-setup queues the Slate key and prints the
six-digit code MokManager asks for at the restart: it lands in Setup's
private folder for the last page to show. Without Secure Boot there is no
key to enroll: the kernel goes in at once, for a trial at the first start,
and nothing is shown. chroot and slate-kernel-setup are stubs here.
"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).parent.parent
SCRIPT = REPO / "usr/libexec/slate-setup-kernel"
ETC = REPO / "etc/calamares"


def run(tmp_path, due=0, enroll_out="", enroll_rc=0):
    log = tmp_path / "log"
    stub = tmp_path / "chroot"
    # chroot <root> /usr/libexec/slate-kernel-setup <command>
    stub.write_text(f"""#!/bin/sh
echo "$*" >> "{log}"
case "$3" in
switch-due) [ {due} = 0 ] && echo yes || echo no; exit {due} ;;
enroll) printf '%s' '{enroll_out}'; exit {enroll_rc} ;;
esac
exit 9
""")
    stub.chmod(0o755)
    private = tmp_path / "private"
    env = dict(os.environ, SLATE_CHROOT=str(stub), SLATE_SETUP_PRIVATE=str(private))
    r = subprocess.run(["sh", str(SCRIPT), str(tmp_path / "target")], env=env,
                       capture_output=True, text=True)
    calls = log.read_text().splitlines() if log.exists() else []
    code = private / "kernel-code"
    return r, calls, (code.read_text().strip() if code.exists() else None), code


def test_secure_boot_code_goes_to_the_last_page(tmp_path):
    r, calls, code, path = run(tmp_path, enroll_out="042137\n")
    assert r.returncode == 0
    assert calls == [f"{tmp_path}/target /usr/libexec/slate-kernel-setup switch-due",
                     f"{tmp_path}/target /usr/libexec/slate-kernel-setup enroll"]
    assert code == "042137"
    assert oct(path.stat().st_mode & 0o777) == "0o600"


def test_without_secure_boot_nothing_to_show(tmp_path):
    # enroll installs the kernel and sets the trial boot, prints nothing
    r, calls, code, _ = run(tmp_path, enroll_out="")
    assert r.returncode == 0 and code is None
    assert any(c.endswith(" enroll") for c in calls)


def test_not_due_nothing_is_asked(tmp_path):
    # an NVIDIA driver without Slate modules, a disk that asks its password...
    r, calls, code, _ = run(tmp_path, due=1)
    assert r.returncode == 0 and code is None
    assert not any(c.endswith(" enroll") for c in calls)


def test_a_failed_enroll_never_stops_the_install(tmp_path):
    r, _, code, _ = run(tmp_path, enroll_out="could not queue the key", enroll_rc=1)
    assert r.returncode == 0 and code is None


def test_only_six_digits_are_ever_shown(tmp_path):
    _, _, code, _ = run(tmp_path, enroll_out="12345\n")
    assert code is None


def test_runs_after_the_driver_and_before_the_logs():
    settings = (ETC / "settings.conf").read_text()
    exec_part = settings[settings.index("- exec:"):]
    steps = [l.strip()[2:] for l in exec_part.splitlines() if l.strip().startswith("- ")]
    assert steps.index("shellprocess@slate_kernel") == steps.index("shellprocess@slate_drivers") + 1
    assert steps.index("shellprocess@slate_kernel") < steps.index("shellprocess@logs")
    conf = (ETC / "modules/shellprocess_slate_kernel.conf").read_text()
    # outside the new system: the code goes to the live session's private folder
    assert "dontChroot: true" in conf
    assert '"-/usr/libexec/slate-setup-kernel ${ROOT}"' in conf


def test_shipped():
    paths = (REPO / "debian/slate-paths").read_text()
    assert "calamares-settings-slate  usr/libexec/slate-setup-kernel" in paths
