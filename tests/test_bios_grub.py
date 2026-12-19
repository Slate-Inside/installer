# SPDX-License-Identifier: GPL-3.0-or-later
"""slate-bios-grub: on a PC started in BIOS mode, grub-pc goes in with the
disk it serves, so GRUB updates reach the start of that disk.

Without it the bootloader step's grub-install is the only one the PC ever
gets: grub-pc-bin brings the files, but no package puts GRUB back on the
disk when it is updated. Here findmnt, lsblk, dpkg, dpkg-query and
debconf-set-selections are stand-ins that record what they were asked.
"""
import os
import pathlib
import re
import subprocess

import yaml

REPO = pathlib.Path(__file__).parent.parent
SCRIPT = REPO / "usr/libexec/slate-bios-grub"
ETC = REPO / "etc/calamares"


def stub(bin_dir, name, body):
    p = bin_dir / name
    p.write_text("#!/bin/sh\n" + body)
    p.chmod(0o755)


def run(tmp_path, efi=False, installed=False, debs=True, source="/dev/sda2[/@]", chain="sda2 part\nsda disk\n",
        dpkg_exit=0, by_id=("ata-QEMU_HARDDISK_QM00001",)):
    log = tmp_path / "log"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    efi_dir = tmp_path / "efi"
    if efi:
        efi_dir.mkdir()
    copy = tmp_path / "grub-pc"
    if debs:
        copy.mkdir()
        (copy / "grub-pc_2.14-2ubuntu2.1_amd64.deb").write_text("x")
        (copy / "grub-gfxpayload-lists_0.7build3_amd64.deb").write_text("x")
    dev = tmp_path / "dev"
    (dev / "disk/by-id").mkdir(parents=True)
    (dev / "sda").write_text("")
    for name in by_id:
        (dev / "disk/by-id" / name).symlink_to("../../sda")
    (dev / "disk/by-id/ata-QEMU_HARDDISK_QM00001-part1").symlink_to("../../sda")
    stub(bin_dir, "findmnt", f'echo "findmnt $*" >> "{log}"\n[ "$3" = /boot ] && exit 1\necho "{source}"\n')
    stub(bin_dir, "lsblk", f'echo "lsblk $*" >> "{log}"\nprintf "{chain}"\n')
    status = "install ok installed" if installed else ""
    stub(bin_dir, "dpkg-query", f'[ -n "{status}" ] && echo "{status}" || exit 1\n')
    stub(bin_dir, "dpkg", f'echo "dpkg $*" >> "{log}"\nexit {dpkg_exit}\n')
    stub(bin_dir, "debconf-set-selections", f'cat >> "{log}"\n')
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", SLATE_EFI_DIR=str(efi_dir),
               SLATE_GRUB_PC_DEBS=str(copy), SLATE_DEV=str(dev))
    r = subprocess.run(["sh", str(SCRIPT)], env=env, capture_output=True, text=True)
    return r, (log.read_text() if log.exists() else ""), copy


def test_bios_installs_grub_pc_for_the_disk_by_its_lasting_name(tmp_path):
    r, log, copy = run(tmp_path)
    assert r.returncode == 0, r.stderr
    assert "grub-pc grub-pc/install_devices multiselect /dev/disk/by-id/ata-QEMU_HARDDISK_QM00001" in log
    assert "grub-pc grub-pc/install_devices_empty boolean false" in log
    # the package list goes first: grub-pc depends on it
    assert re.search(r"dpkg -i \S*grub-gfxpayload-lists_\S+ \S*grub-pc_\S+", log)
    # the copy in the image is not needed any more
    assert not copy.exists()


def test_the_disk_is_found_through_luks_and_a_btrfs_subvolume(tmp_path):
    r, log, _ = run(tmp_path, source="/dev/mapper/luks-1234[/@]",
                    chain="luks-1234 crypt\nsda2 part\nsda disk\n")
    assert "lsblk -nrso NAME,TYPE /dev/mapper/luks-1234" in log
    assert "install_devices multiselect /dev/disk/by-id/ata-QEMU_HARDDISK_QM00001" in log


def test_without_a_lasting_name_the_kernel_name_is_used(tmp_path):
    r, log, _ = run(tmp_path, by_id=())
    assert "install_devices multiselect /dev/sda\n" in log


def test_uefi_only_drops_the_copy(tmp_path):
    r, log, copy = run(tmp_path, efi=True)
    assert r.returncode == 0
    assert "dpkg" not in log and "install_devices" not in log
    assert not copy.exists()


def test_grub_pc_already_there_is_left_alone(tmp_path):
    r, log, _ = run(tmp_path, installed=True)
    assert "dpkg -i" not in log and "install_devices" not in log


def test_an_image_without_the_copy_never_fails_the_install(tmp_path):
    r, log, _ = run(tmp_path, debs=False)
    assert r.returncode == 0 and "dpkg -i" not in log


def test_a_failed_dpkg_never_fails_the_install(tmp_path):
    r, log, copy = run(tmp_path, dpkg_exit=1)
    assert r.returncode == 0
    assert "did not go in" in r.stderr


def test_unknown_disk_changes_nothing(tmp_path):
    r, log, _ = run(tmp_path, chain="")
    assert r.returncode == 0 and "dpkg -i" not in log


def test_the_step_runs_after_the_bootloader_and_before_the_menu_titles():
    settings = yaml.safe_load((ETC / "settings.conf").read_text())
    steps = [s for block in settings["sequence"] for s in block.get("exec", [])]
    assert steps.index("shellprocess@slate_bios") > steps.index("bootloader")
    # grub-pc's postinst writes the menu; the titles pass comes after it
    assert steps.index("shellprocess@slate_bios") < steps.index("shellprocess@slate_grub")
    inst = {i["id"]: i for i in settings["instances"]}
    assert inst["slate_bios"]["config"] == "shellprocess_slate_bios.conf"
    conf = yaml.safe_load((ETC / "modules/shellprocess_slate_bios.conf").read_text())
    assert conf["dontChroot"] is False
    # "-": the GRUB the bootloader step wrote already starts the PC
    assert conf["script"] == ["-/usr/libexec/slate-bios-grub"]


def test_shipped_with_setup():
    assert "calamares-settings-slate  usr/libexec/slate-bios-grub\n" in (REPO / "debian/slate-paths").read_text()
