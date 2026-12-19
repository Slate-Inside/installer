// SPDX-License-Identifier: GPL-3.0-or-later
//
// slate-first-run: the welcome after the first sign-in, including the
// disk recovery key on an encrypted install.
//
// Why this program exists at all. The installer's encryption job
// (usr/lib/calamares/modules/slateencryption/main.py) shows the key itself
// ONLY when /usr/bin/slate-first-run is missing from the new system, and
// what it shows is a kdialog --msgbox: a QtWidgets message box, carrying
// the 48 digits in plain text, with one OK button and none of the Slate
// look, because kdialog cannot load org.slate.setup. That box had been the
// first window of every encrypted Slate install since the job was written,
// for the simple reason that this binary did not exist. Shipping it is
// what turns that branch off -- leave_notice() already looks for this
// path.
//
// The window and the page do no file work: everything that touches the
// disk is in Keeper below, so the page can be driven with a fake key
// (tests/ui/tst_firstrun.qml).
#include <QGuiApplication>
#include <QDir>
#include <QFile>
#include <QQmlApplicationEngine>
#include <QProcess>
#include <QSaveFile>
#include <QStandardPaths>
#include <QTextStream>
#include <QUrl>
#include <QVariant>

#include "stamps.h"

namespace {

// Where the installer leaves the key, and where Settings' security page
// is meant to read it (slateencryption/main.py: KEY_FILE).
QString keyPath()
{
    return QDir::homePath() + QStringLiteral("/.local/share/slate/recovery-key");
}

class Keeper : public QObject
{
    Q_OBJECT
public:
    using QObject::QObject;

    // The key as the installer wrote it, or empty when there is none --
    // an install that was not encrypted.
    QString readKey() const
    {
        QFile file(keyPath());
        if (!file.open(QIODevice::ReadOnly | QIODevice::Text))
            return {};
        // a key is 55 characters; refuse to read a file that is not one
        return QString::fromLatin1(file.read(256)).trimmed();
    }

    Q_INVOKABLE QString documentsFolder() const
    {
        const QString documents = QStandardPaths::writableLocation(QStandardPaths::DocumentsLocation);
        return QUrl::fromLocalFile(documents.isEmpty() ? QDir::homePath() : documents).toString();
    }

    Q_INVOKABLE QString suggestedName() const
    {
        return QStringLiteral("Slate recovery key.txt");
    }

    // A copy the person keeps. 0600 like the key file itself: a copy of a
    // secret is still a secret, even when its owner chose where it goes.
    Q_INVOKABLE bool saveCopy(const QUrl &where, const QString &key, const QString &why) const
    {
        if (!where.isLocalFile() || key.isEmpty())
            return false;
        QSaveFile file(where.toLocalFile());
        if (!file.open(QIODevice::WriteOnly | QIODevice::Text))
            return false;
        file.setPermissions(QFileDevice::ReadOwner | QFileDevice::WriteOwner);
        QTextStream out(&file);
        out << key << "\n\n" << why << "\n";
        out.flush();
        return out.status() == QTextStream::Ok && file.commit();
    }

    Q_INVOKABLE bool markSaved() const
    {
        return FirstRun::writeStamp(FirstRun::recoveryStamp(), "[First run]\nRecoveryKey=saved\n");
    }

    Q_INVOKABLE bool markWelcomeDone() const
    {
        return FirstRun::markWelcomeDone();
    }

    Q_INVOKABLE bool openApp(const QString &app, const QStringList &args) const
    {
        return QProcess::startDetached(app, args);
    }
};

} // namespace

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    QGuiApplication::setApplicationName(QStringLiteral("slate-first-run"));
    QGuiApplication::setDesktopFileName(QStringLiteral("slate-first-run"));

    const bool manual = app.arguments().contains(QStringLiteral("--welcome"));
    Keeper keeper;
    const QString key = manual || QFile::exists(FirstRun::recoveryStamp()) ? QString() : keeper.readKey();
    if (!manual && key.isEmpty() && QFile::exists(FirstRun::welcomeStamp()))
        return 0;

    QQmlApplicationEngine engine;
    engine.setInitialProperties({
        {QStringLiteral("keeper"), QVariant::fromValue(&keeper)},
        {QStringLiteral("recoveryKey"), key},
    });
    engine.load(QUrl(QStringLiteral("qrc:/slate/firstrun/Main.qml")));
    if (engine.rootObjects().isEmpty())
        return 1;
    return QGuiApplication::exec();
}

#include "main.moc"
