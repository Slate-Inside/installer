#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Gets the disk ready the way the person chose on Slate's disk page: erased,
# Windows made smaller, free space used, or one partition replaced. Always
# btrfs. Leaves in GlobalStorage what the jobs after it read.
#
# The page leaves its answer in /run/slate-setup/answer-disk, and the disk
# password in /run/slate-setup-root, a folder only root can enter (a page
# can't write to GlobalStorage). The disk is read again here: an answer that
# no longer matches what is on the disk stops the install before anything
# is written.

import json
import os
import stat
import subprocess
import sys

import libcalamares

# Calamares runs this file without its folder on the import path.
sys.path.insert(0, libcalamares.job.working_path)
sys.dont_write_bytecode = True

import slatedisk_extras as extras
import slatedisk_keep as keep
from slatedisk_apply import BACKUP_DIR, CommandFailed, Writer, write_private
from slatedisk_core import Refused, plan
from slatedisk_finish import keep_storage
from slatedisk_probe import find_files_to_keep, hardware_of, mounted_read_only, read_machine, table_of

ANSWERS = "/run/slate-setup"
ANSWER = os.path.join(ANSWERS, "answer-disk")
# slate-setup-private makes it 0700 and the file in it 0600, empty
PASSPHRASE = os.path.join("/run/slate-setup-root", "answer-disk-passphrase")
CHOICES = os.path.join(ANSWERS, "choices")
ANSWER_LIMIT = 16 * 1024

TEXT = {
    "en": {"name": "Getting the disk ready",
           "title": "Slate couldn't get the disk ready",
           "untouched": "Nothing on the disk was changed.",
           "no-choice": "No choice was made on the disk page.",
           "no-efi": "Slate couldn't tell how this computer starts (UEFI or BIOS). Restart it from the USB stick and try again.",
           "no-passphrase": "The disk password didn't reach the install. Start Setup again.",
           "live": "This is the disk Slate started from.",
           "in-use": "This disk is in use.",
           "unreadable": "Slate couldn't read this disk.",
           "unsafe-folder": "A folder Slate needs while installing isn't safe to use. Start Setup again.",
           "disk-changed": "The disk changed after you chose how to use it. Start Setup again and choose again.",
           "too-small": "There isn't enough room on this disk for Slate.",
           "old-table": "This disk uses an older layout that can't hold Slate next to another system.",
           "shared-efi": "Another system of the same family starts from this disk, and Slate would replace how it starts.",
           "not-offered": "That partition belongs to another system and can't be used.",
           "cannot-shrink": "That volume can't be made smaller.",
           "keep-out-of-range": "The size chosen for the other system no longer fits. Start Setup again.",
           "table-mismatch": "The disk doesn't read back the way it was written, so Slate stopped before formatting anything.",
           "full-table": "This disk's older layout has no room left for two more partitions.",
           "linux-check": "The other system's volume needs a check. Start it, shut it down normally, then try again.",
           "linux-hibernated": "The other system on this disk is hibernated. Start it and shut it down normally.",
           "linux-unknown": "Slate couldn't read the other system's volume well enough to resize it.",
           "btrfs-multi": "The other system's volume spans several disks, so Slate can't make it smaller.",
           "xfs": "An XFS volume can't be made smaller.",
           "encrypted": "The other system's volume is encrypted, so Slate can't make it smaller.",
           "lvm": "The other system uses LVM volumes, which Slate can't make smaller.",
           "cannot-keep": "Slate can no longer find the files it was going to keep. Start Setup again.",
           "keep-room": "There's no longer enough room on this disk to keep your files.",
           "keep-unreadable": "Some of the files Slate was going to keep can't be read.",
           "keep-copy": "Slate couldn't copy all of your files, so it stopped before deleting anything. The other system is still there, only smaller.",
           "failed": "A disk command failed:"},
    "fr": {"name": "Préparation du disque",
           "title": "Slate n'a pas pu préparer le disque",
           "untouched": "Rien n'a été modifié sur le disque.",
           "no-choice": "Aucun choix n'a été fait sur la page Disque.",
           "no-efi": "Cet ordinateur a démarré dans son ancien mode BIOS. Slate a besoin d'UEFI : activez-le dans les réglages de l'ordinateur et recommencez.",
           "no-passphrase": "Le mot de passe du disque n'est pas arrivé jusqu'à l'installation. Relancez l'installation.",
           "live": "C'est le disque depuis lequel Slate a démarré.",
           "in-use": "Ce disque est utilisé.",
           "unreadable": "Slate n'a pas pu lire ce disque.",
           "unsafe-folder": "Un dossier dont Slate a besoin pendant l'installation n'est pas sûr. Relancez l'installation.",
           "disk-changed": "Le disque a changé après votre choix. Relancez l'installation et choisissez de nouveau.",
           "too-small": "Il n'y a pas assez de place sur ce disque pour Slate.",
           "old-table": "Ce disque utilise une ancienne disposition qui ne peut pas accueillir Slate à côté d'un autre système.",
           "shared-efi": "Un autre système de la même famille démarre depuis ce disque, et Slate remplacerait son démarrage.",
           "not-offered": "Cette partition appartient à un autre système et ne peut pas être utilisée.",
           "cannot-shrink": "Ce volume ne peut pas être réduit.",
           "keep-out-of-range": "La taille choisie pour l'autre système ne convient plus. Relancez l'installation.",
           "table-mismatch": "Le disque ne se relit pas comme il a été écrit : Slate s'est arrêté avant de formater quoi que ce soit.",
           "full-table": "L'ancienne disposition de ce disque n'a plus de place pour deux partitions de plus.",
           "linux-check": "Le volume de l'autre système doit être vérifié. Démarrez-le, éteignez-le normalement, puis réessayez.",
           "linux-hibernated": "L'autre système de ce disque est en veille prolongée. Démarrez-le et éteignez-le normalement.",
           "linux-unknown": "Slate n'a pas pu lire assez bien le volume de l'autre système pour le redimensionner.",
           "btrfs-multi": "Le volume de l'autre système s'étend sur plusieurs disques : Slate ne peut pas le réduire.",
           "xfs": "Un volume XFS ne peut pas être réduit.",
           "encrypted": "Le volume de l'autre système est chiffré : Slate ne peut pas le réduire.",
           "lvm": "L'autre système utilise des volumes LVM, que Slate ne peut pas réduire.",
           "cannot-keep": "Slate ne retrouve plus les fichiers qu'il devait garder. Relancez l'installation.",
           "keep-room": "Il n'y a plus assez de place sur ce disque pour garder vos fichiers.",
           "keep-unreadable": "Certains des fichiers que Slate devait garder ne peuvent pas être lus.",
           "keep-copy": "Slate n'a pas pu copier tous vos fichiers : il s'est arrêté avant de supprimer quoi que ce soit. L'autre système est toujours là, seulement plus petit.",
           "failed": "Une commande de disque a échoué :"},
}
TEXT["es"] = {"name": "Preparando el disco",
              "title": "Slate no pudo preparar el disco",
              "untouched": "No se cambió nada en el disco.",
              "no-choice": "No se eligió nada en la página del disco.",
              "no-efi": "Slate no pudo saber cómo se inicia este equipo (UEFI o BIOS). Reinícialo desde la memoria USB e inténtalo de nuevo.",
              "no-passphrase": "La contraseña del disco no llegó a la instalación. Vuelve a iniciar la instalación.",
              "live": "Este es el disco desde el que se inició Slate.",
              "in-use": "Este disco está en uso.",
              "unreadable": "Slate no pudo leer este disco.",
              "unsafe-folder": "Una carpeta que Slate necesita durante la instalación no es segura. Vuelve a iniciar la instalación.",
              "disk-changed": "El disco cambió después de que elegiste cómo usarlo. Vuelve a iniciar la instalación y elige de nuevo.",
              "too-small": "No hay suficiente espacio en este disco para Slate.",
              "old-table": "Este disco usa una distribución antigua que no admite Slate junto a otro sistema.",
              "shared-efi": "Otro sistema de la misma familia se inicia desde este disco, y Slate reemplazaría su forma de iniciarse.",
              "not-offered": "Esa partición pertenece a otro sistema y no se puede usar.",
              "cannot-shrink": "Ese volumen no se puede reducir.",
              "keep-out-of-range": "El tamaño elegido para el otro sistema ya no cabe. Vuelve a iniciar la instalación.",
              "table-mismatch": "El disco no se lee tal como se escribió, así que Slate se detuvo antes de formatear nada.",
              "full-table": "La distribución antigua de este disco no tiene sitio para dos particiones más.",
              "linux-check": "El volumen del otro sistema necesita una revisión. Inícialo, apágalo normalmente e inténtalo de nuevo.",
              "linux-hibernated": "El otro sistema de este disco está hibernado. Inícialo y apágalo normalmente.",
              "linux-unknown": "Slate no pudo leer el volumen del otro sistema lo bastante bien para cambiar su tamaño.",
              "btrfs-multi": "El volumen del otro sistema ocupa varios discos, así que Slate no puede reducirlo.",
              "xfs": "Un volumen XFS no se puede reducir.",
              "encrypted": "El volumen del otro sistema está cifrado, así que Slate no puede reducirlo.",
              "lvm": "El otro sistema usa volúmenes LVM, que Slate no puede reducir.",
              "cannot-keep": "Slate ya no encuentra los archivos que iba a conservar. Vuelve a iniciar la instalación.",
              "keep-room": "Ya no hay suficiente espacio en este disco para conservar tus archivos.",
              "keep-unreadable": "Algunos de los archivos que Slate iba a conservar no se pueden leer.",
              "keep-copy": "Slate no pudo copiar todos tus archivos, así que se detuvo antes de eliminar nada. El otro sistema sigue ahí, solo que más pequeño.",
              "failed": "Falló un comando de disco:"}
TEXT["de"] = {"name": "Datenträger wird vorbereitet",
              "title": "Slate konnte den Datenträger nicht vorbereiten",
              "untouched": "Auf dem Datenträger wurde nichts geändert.",
              "no-choice": "Auf der Seite „Datenträger“ wurde keine Auswahl getroffen.",
              "no-efi": "Slate konnte nicht erkennen, wie dieser Computer startet (UEFI oder BIOS). Starten Sie ihn vom USB-Stick neu, und versuchen Sie es erneut.",
              "no-passphrase": "Das Datenträgerkennwort ist nicht bei der Installation angekommen. Starten Sie Setup erneut.",
              "live": "Dies ist der Datenträger, von dem Slate gestartet wurde.",
              "in-use": "Dieser Datenträger wird verwendet.",
              "unreadable": "Slate konnte diesen Datenträger nicht lesen.",
              "unsafe-folder": "Ein Ordner, den Slate bei der Installation benötigt, ist nicht sicher. Starten Sie Setup erneut.",
              "disk-changed": "Der Datenträger hat sich geändert, nachdem Sie seine Verwendung ausgewählt haben. Starten Sie Setup erneut, und wählen Sie noch einmal.",
              "too-small": "Auf diesem Datenträger ist nicht genug Platz für Slate.",
              "old-table": "Dieser Datenträger verwendet ein älteres Layout, auf dem Slate nicht neben einem anderen System Platz findet.",
              "shared-efi": "Ein anderes System derselben Familie startet von diesem Datenträger, und Slate würde dessen Startvorgang ersetzen.",
              "not-offered": "Diese Partition gehört zu einem anderen System und kann nicht verwendet werden.",
              "cannot-shrink": "Dieses Volume kann nicht verkleinert werden.",
              "keep-out-of-range": "Die für das andere System gewählte Größe passt nicht mehr. Starten Sie Setup erneut.",
              "table-mismatch": "Der Datenträger liest sich nicht so, wie er geschrieben wurde. Slate hat daher vor dem Formatieren angehalten.",
              "full-table": "Das ältere Layout dieses Datenträgers bietet keinen Platz für zwei weitere Partitionen.",
              "linux-check": "Das Volume des anderen Systems muss geprüft werden. Starten Sie es, fahren Sie es normal herunter, und versuchen Sie es erneut.",
              "linux-hibernated": "Das andere System auf diesem Datenträger befindet sich im Ruhezustand. Starten Sie es, und fahren Sie es normal herunter.",
              "linux-unknown": "Slate konnte das Volume des anderen Systems nicht gut genug lesen, um seine Größe zu ändern.",
              "btrfs-multi": "Das Volume des anderen Systems erstreckt sich über mehrere Datenträger, daher kann Slate es nicht verkleinern.",
              "xfs": "Ein XFS-Volume kann nicht verkleinert werden.",
              "encrypted": "Das Volume des anderen Systems ist verschlüsselt, daher kann Slate es nicht verkleinern.",
              "lvm": "Das andere System verwendet LVM-Volumes, die Slate nicht verkleinern kann.",
              "cannot-keep": "Slate findet die Dateien, die behalten werden sollten, nicht mehr. Starten Sie Setup erneut.",
              "keep-room": "Auf diesem Datenträger ist nicht mehr genug Platz, um Ihre Dateien zu behalten.",
              "keep-unreadable": "Einige der Dateien, die Slate behalten sollte, können nicht gelesen werden.",
              "keep-copy": "Slate konnte nicht alle Ihre Dateien kopieren und hat daher angehalten, bevor etwas gelöscht wurde. Das andere System ist noch vorhanden, nur kleiner.",
              "failed": "Ein Datenträgerbefehl ist fehlgeschlagen:"}
TEXT["pt_BR"] = {"name": "Preparando o disco",
                 "title": "O Slate não conseguiu preparar o disco",
                 "untouched": "Nada foi alterado no disco.",
                 "no-choice": "Nenhuma escolha foi feita na página do disco.",
                 "no-efi": "O Slate não conseguiu saber como este computador inicia (UEFI ou BIOS). Reinicie-o pelo pen drive e tente novamente.",
                 "no-passphrase": "A senha do disco não chegou à instalação. Inicie a instalação novamente.",
                 "live": "Este é o disco a partir do qual o Slate foi iniciado.",
                 "in-use": "Este disco está em uso.",
                 "unreadable": "O Slate não conseguiu ler este disco.",
                 "unsafe-folder": "Uma pasta de que o Slate precisa durante a instalação não é segura. Inicie a instalação novamente.",
                 "disk-changed": "O disco mudou depois que você escolheu como usá-lo. Inicie a instalação novamente e escolha outra vez.",
                 "too-small": "Não há espaço suficiente neste disco para o Slate.",
                 "old-table": "Este disco usa um layout antigo que não comporta o Slate ao lado de outro sistema.",
                 "shared-efi": "Outro sistema da mesma família inicia a partir deste disco, e o Slate substituiria a forma como ele inicia.",
                 "not-offered": "Essa partição pertence a outro sistema e não pode ser usada.",
                 "cannot-shrink": "Esse volume não pode ser reduzido.",
                 "keep-out-of-range": "O tamanho escolhido para o outro sistema não cabe mais. Inicie a instalação novamente.",
                 "table-mismatch": "O disco não é lido da forma como foi gravado, então o Slate parou antes de formatar qualquer coisa.",
                 "full-table": "O layout antigo deste disco não tem espaço para mais duas partições.",
                 "linux-check": "O volume do outro sistema precisa de uma verificação. Inicie-o, desligue-o normalmente e tente novamente.",
                 "linux-hibernated": "O outro sistema neste disco está hibernado. Inicie-o e desligue-o normalmente.",
                 "linux-unknown": "O Slate não conseguiu ler o volume do outro sistema bem o suficiente para redimensioná-lo.",
                 "btrfs-multi": "O volume do outro sistema ocupa vários discos, então o Slate não pode reduzi-lo.",
                 "xfs": "Um volume XFS não pode ser reduzido.",
                 "encrypted": "O volume do outro sistema está criptografado, então o Slate não pode reduzi-lo.",
                 "lvm": "O outro sistema usa volumes LVM, que o Slate não pode reduzir.",
                 "cannot-keep": "O Slate não encontra mais os arquivos que ia manter. Inicie a instalação novamente.",
                 "keep-room": "Não há mais espaço suficiente neste disco para manter seus arquivos.",
                 "keep-unreadable": "Alguns dos arquivos que o Slate ia manter não podem ser lidos.",
                 "keep-copy": "O Slate não conseguiu copiar todos os seus arquivos, então parou antes de excluir qualquer coisa. O outro sistema continua lá, só que menor.",
                 "failed": "Um comando de disco falhou:"}
TEXT["it"] = {"name": "Preparazione del disco",
              "title": "Slate non è riuscito a preparare il disco",
              "untouched": "Sul disco non è stato modificato nulla.",
              "no-choice": "Nella pagina del disco non è stata fatta alcuna scelta.",
              "no-efi": "Slate non è riuscito a capire come si avvia questo computer (UEFI o BIOS). Riavvialo dalla chiavetta USB e riprova.",
              "no-passphrase": "La password del disco non è arrivata all'installazione. Riavvia l'installazione.",
              "live": "Questo è il disco da cui è stato avviato Slate.",
              "in-use": "Questo disco è in uso.",
              "unreadable": "Slate non è riuscito a leggere questo disco.",
              "unsafe-folder": "Una cartella che serve a Slate durante l'installazione non è sicura. Riavvia l'installazione.",
              "disk-changed": "Il disco è cambiato dopo che hai scelto come usarlo. Riavvia l'installazione e scegli di nuovo.",
              "too-small": "Su questo disco non c'è abbastanza spazio per Slate.",
              "old-table": "Questo disco usa uno schema precedente che non può contenere Slate accanto a un altro sistema.",
              "shared-efi": "Un altro sistema della stessa famiglia si avvia da questo disco e Slate sostituirebbe il suo modo di avviarsi.",
              "not-offered": "Quella partizione appartiene a un altro sistema e non può essere usata.",
              "cannot-shrink": "Quel volume non può essere ridotto.",
              "keep-out-of-range": "La dimensione scelta per l'altro sistema non è più adatta. Riavvia l'installazione.",
              "table-mismatch": "Il disco non si rilegge come è stato scritto, quindi Slate si è fermato prima di formattare qualsiasi cosa.",
              "full-table": "Lo schema precedente di questo disco non ha più spazio per altre due partizioni.",
              "linux-check": "Il volume dell'altro sistema deve essere controllato. Avvialo, arrestalo normalmente e riprova.",
              "linux-hibernated": "L'altro sistema su questo disco è in ibernazione. Avvialo e arrestalo normalmente.",
              "linux-unknown": "Slate non è riuscito a leggere il volume dell'altro sistema abbastanza bene da ridimensionarlo.",
              "btrfs-multi": "Il volume dell'altro sistema occupa più dischi, quindi Slate non può ridurlo.",
              "xfs": "Un volume XFS non può essere ridotto.",
              "encrypted": "Il volume dell'altro sistema è crittografato, quindi Slate non può ridurlo.",
              "lvm": "L'altro sistema usa volumi LVM, che Slate non può ridurre.",
              "cannot-keep": "Slate non trova più i file che doveva mantenere. Riavvia l'installazione.",
              "keep-room": "Su questo disco non c'è più abbastanza spazio per mantenere i tuoi file.",
              "keep-unreadable": "Alcuni dei file che Slate doveva mantenere non si possono leggere.",
              "keep-copy": "Slate non è riuscito a copiare tutti i tuoi file, quindi si è fermato prima di eliminare qualsiasi cosa. L'altro sistema c'è ancora, solo più piccolo.",
              "failed": "Un comando del disco non è riuscito:"}
TEXT["uk"] = {
              "name": "Підготовка диска",
              "title": "Slate не вдалося підготувати диск",
              "untouched": "На диску нічого не змінено.",
              "no-choice": "На сторінці диска не зроблено вибору.",
              "no-efi": "Slate не зміг визначити, як запускається цей комп’ютер (UEFI чи BIOS). Перезавантажте його з USB-накопичувача та спробуйте знову.",
              "no-passphrase": "Пароль диска не надійшов до встановлення. Запустіть встановлення знову.",
              "live": "Це диск, із якого запущено Slate.",
              "in-use": "Цей диск використовується.",
              "unreadable": "Slate не зміг прочитати цей диск.",
              "unsafe-folder": "Тека, потрібна Slate під час встановлення, небезпечна для використання. Запустіть встановлення знову.",
              "disk-changed": "Диск змінився після того, як ви обрали спосіб його використання. Запустіть встановлення знову та зробіть вибір повторно.",
              "too-small": "На цьому диску недостатньо місця для Slate.",
              "old-table": "Цей диск має старішу розмітку, яка не може вмістити Slate поруч з іншою системою.",
              "shared-efi": "Із цього диска запускається інша система тієї ж родини, і Slate замінив би спосіб її запуску.",
              "not-offered": "Цей розділ належить іншій системі й не може бути використаний.",
              "cannot-shrink": "Цей том неможливо зменшити.",
              "keep-out-of-range": "Обраний розмір для іншої системи більше не вміщується. Запустіть встановлення знову.",
              "table-mismatch": "Диск читається не так, як був записаний, тому Slate зупинився до форматування.",
              "full-table": "У старішій розмітці цього диска немає місця ще для двох розділів.",
              "linux-check": "Том іншої системи потребує перевірки. Запустіть її, вимкніть у звичайний спосіб і спробуйте знову.",
              "linux-hibernated": "Інша система на цьому диску перебуває в режимі гібернації. Запустіть її та вимкніть у звичайний спосіб.",
              "linux-unknown": "Slate не зміг достатньо надійно прочитати том іншої системи, щоб змінити його розмір.",
              "btrfs-multi": "Том іншої системи охоплює кілька дисків, тому Slate не може його зменшити.",
              "xfs": "Том XFS неможливо зменшити.",
              "encrypted": "Том іншої системи зашифровано, тому Slate не може його зменшити.",
              "lvm": "Інша система використовує томи LVM, які Slate не може зменшити.",
              "cannot-keep": "Slate більше не може знайти файли, які збирався зберегти. Запустіть встановлення знову.",
              "keep-room": "На цьому диску більше недостатньо місця для збереження ваших файлів.",
              "keep-unreadable": "Деякі з файлів, які Slate збирався зберегти, не вдається прочитати.",
              "keep-copy": "Slate не зміг скопіювати всі ваші файли, тому зупинився до видалення будь-чого. Інша система досі на місці, лише менша.",
              "failed": "Команда роботи з диском завершилася помилкою:"
}
# what the windows findings say comes from the page's own strings; here the
# install only has to say it stopped
for words in TEXT.values():
    for code in ("bitlocker", "hibernated", "ntfs-dirty", "ntfs-check", "ntfs-busy", "ntfs-unknown"):
        words[code] = words["cannot-shrink"]

def chosen_lang():
    try:
        with open(CHOICES, encoding="utf-8", errors="replace") as f:
            for line in f.read(64 * 1024).splitlines():
                key, _, value = line.partition("=")
                if key.strip() == "lang" and value.strip().strip("\"'") in TEXT:
                    return value.strip().strip("\"'")
    except OSError:
        pass
    return "en"


def pretty_name():
    return TEXT[chosen_lang()]["name"]


def read_answer():
    try:
        with open(ANSWER, encoding="utf-8") as f:
            return json.loads(f.read(ANSWER_LIMIT))
    except (OSError, ValueError):
        return {}


def take_passphrase():
    """The disk password, gone from /run once read, whether it is used or not.

    Never through a link, and only from a file root owns."""
    try:
        fd = os.open(PASSPHRASE, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError:
        fd = None
    text = ""
    if fd is not None:
        with os.fdopen(fd, encoding="utf-8", errors="replace") as f:
            info = os.fstat(f.fileno())
            if stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid():
                text = f.read(4096)
    try:
        os.unlink(PASSPHRASE)
    except OSError:
        pass
    return text


def run_command(argv, feed=None, tolerate=False):
    """A command, its stdout; what is fed to it never reaches the log."""
    libcalamares.utils.debug("slatedisk: " + " ".join(argv))
    done = subprocess.run(argv, input=feed, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, errors="replace", stdin=None if feed is not None else subprocess.DEVNULL)
    if done.returncode != 0 and not tolerate:
        raise CommandFailed(argv, done.returncode, done.stderr)
    return done.stdout


def fill_storage(gs, made, plan_made):
    gs.insert("partitions", made)
    firmware = plan_made.get("firmware", "efi")
    gs.insert("firmwareType", firmware)
    if firmware == "efi":
        gs.insert("efiSystemPartition", "/boot/efi")
        gs.insert("efiSystemPartitionName", "EFI")
    else:
        # the bootloader job puts GRUB at the start of this disk
        gs.insert("bootLoader", {"installPath": plan_made["disk"]})
    gs.insert("armInstall", False)
    gs.insert("reuseHome", False)
    gs.insert("luksFileSystemType", "luks2")
    # the fstab step makes the swap file from this
    install = {"erase": "erase", "shrink": "alongside", "free": "alongside",
               "replace": "replace", "keep": "replace"}[plan_made["mode"]]
    gs.insert("partitionChoices", {"install": install, "swap": "file"})
    kept = keep_storage(plan_made, made)
    if kept:
        gs.insert("slateKeep", kept)


# the old system's networks with their keys, for the slatekeep job
WIFI = os.path.join(BACKUP_DIR, "keep-wifi")


def save_wifi(disk, kept):
    """The old system's saved Wi-Fi networks, keys and all, read before it
    goes and left in root's own folder for the slatekeep job. A bonus: a
    failure here only means the networks are typed again."""
    if not kept or kept.get("system") != "linux":
        return
    part = next((p for p in disk["parts"] if p["node"] == kept["source"]), None)
    if part is None:
        return
    try:
        with mounted_read_only(part) as top:
            where = keep.root_of(top) if top else None
            connections = extras.wifi_connections(os.path.join(top, where)) if where is not None else []
        if connections:
            write_private(WIFI, json.dumps(connections, ensure_ascii=False))
    except (OSError, Refused) as no:
        libcalamares.utils.warning(f"slatedisk: Wi-Fi networks not kept: {no}")


def run():
    words = TEXT[chosen_lang()]
    answer = read_answer()
    passphrase = take_passphrase()
    if not answer.get("encrypt"):
        passphrase = ""
    try:
        firmware, disks = read_machine(look=False)
        disk = next((d for d in disks if d["node"] == answer.get("disk")), None)
        if disk is None:
            raise Refused("disk-changed" if answer else "no-choice")
        if answer.get("mode") == "keep":
            # read the chosen volume again, mounted read only, right before the plan
            find_files_to_keep(disks, only=answer.get("partition"))
        made_plan = plan(disk, firmware, answer, bool(passphrase), disks)
    except Refused as no:
        libcalamares.utils.warning(f"slatedisk: refused: {no}")
        return (words["title"], words.get(no.code, no.code) + " " + words["untouched"])

    def read_table(node):
        table = table_of(node)
        if table is None:
            # what was just written can't be read back: stop before formatting
            raise Refused("table-mismatch", node)
        return {"parts": [{"node": p["node"], "start": int(p["start"]), "sectors": int(p["size"]),
                           "type": str(p.get("type", ""))} for p in table.get("partitions", [])]}

    writer = Writer(run_command, read_table,
                    note=lambda text: libcalamares.utils.debug("slatedisk: " + text),
                    progress=libcalamares.job.setprogress,
                    identify=hardware_of)
    save_wifi(disk, made_plan.get("keep"))
    try:
        made = writer.apply(made_plan, disk, passphrase)
        kept = made_plan.get("keep")
        if kept and kept["way"] == "home":
            # the other system's /home, as it is: Slate mounts it, never formats it
            made.append(writer._entry(kept["home"], "/home", kept["homeFs"], "", False))
    except Refused as no:
        libcalamares.utils.warning(f"slatedisk: refused: {no}")
        return (words["title"], words.get(no.code, no.code))
    except CommandFailed as failed:
        libcalamares.utils.warning(f"slatedisk: {failed}")
        return (words["title"], f"{words['failed']} {failed}")
    fill_storage(libcalamares.globalstorage, made, made_plan)
    return None
