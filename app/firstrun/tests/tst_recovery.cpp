// SPDX-License-Identifier: GPL-3.0-or-later
#include <QCoreApplication>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QProcess>
#include <QTemporaryDir>
#include <QTest>
#include <QUrl>

namespace {
const QByteArray key("111111-222222-333333-444444-555555-666666-777777-888888");

bool writeFile(const QString &path, const QByteArray &contents)
{
    QFile file(path);
    return QDir().mkpath(QFileInfo(path).absolutePath())
        && file.open(QIODevice::WriteOnly) && file.write(contents) == contents.size();
}

void start(QProcess &process, const QTemporaryDir &home, const QStringList &args = {})
{
    auto env = QProcessEnvironment::systemEnvironment();
    env.insert(QStringLiteral("HOME"), home.path());
    env.insert(QStringLiteral("XDG_CONFIG_HOME"), home.filePath(QStringLiteral(".config")));
    env.insert(QStringLiteral("QT_QPA_PLATFORM"), QStringLiteral("offscreen"));
    process.setProcessEnvironment(env);
    process.setProcessChannelMode(QProcess::ForwardedChannels);
    process.start(QCoreApplication::applicationDirPath() + QStringLiteral("/firstrun-test-app"), args);
}
}

class RecoveryTest : public QObject
{
    Q_OBJECT

private slots:
    void autostartOffersPendingKeyAfterWelcome()
    {
        QTemporaryDir home;
        QVERIFY(home.isValid());
        QVERIFY(writeFile(home.filePath(QStringLiteral(".config/slate/welcome-done")), "done\n"));
        const QString keyPath = home.filePath(QStringLiteral(".local/share/slate/recovery-key"));
        QVERIFY(writeFile(keyPath, key + '\n'));

        QProcess process;
        start(process, home);
        QVERIFY(process.waitForFinished(10000));
        QCOMPARE(process.exitStatus(), QProcess::NormalExit);
        QCOMPARE(process.exitCode(), 42); // The test page received the key.

        QVERIFY(writeFile(home.filePath(QStringLiteral(".config/slate-first-run")), "[First run]\nRecoveryKey=saved\n"));
        start(process, home);
        QVERIFY(process.waitForFinished(10000));
        QCOMPARE(process.exitStatus(), QProcess::NormalExit);
        QCOMPARE(process.exitCode(), 0);

        QVERIFY(QFile::remove(home.filePath(QStringLiteral(".config/slate-first-run"))));
        QVERIFY(QFile::remove(keyPath));
        start(process, home);
        QVERIFY(process.waitForFinished(10000));
        QCOMPARE(process.exitStatus(), QProcess::NormalExit);
        QCOMPARE(process.exitCode(), 0);
    }

    void saveCopyWritesKeyAndExplanation()
    {
        QTemporaryDir home;
        QVERIFY(home.isValid());
        QVERIFY(writeFile(home.filePath(QStringLiteral(".local/share/slate/recovery-key")), key + '\n'));
        QFile copy(home.filePath(QStringLiteral("Slate recovery key.txt")));

        QProcess process;
        start(process, home, {QUrl::fromLocalFile(copy.fileName()).toString()});
        QVERIFY(process.waitForFinished(10000));
        QCOMPARE(process.exitStatus(), QProcess::NormalExit);
        QCOMPARE(process.exitCode(), 0);
        QVERIFY(copy.open(QIODevice::ReadOnly));
        QCOMPARE(copy.readAll(), key + "\n\nKeep this copy safe.\n");
    }
};

QTEST_GUILESS_MAIN(RecoveryTest)
#include "tst_recovery.moc"
