// SPDX-License-Identifier: GPL-3.0-or-later
#include "stamps.h"

#include <QCoreApplication>
#include <QFile>
#include <QTemporaryDir>

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    QTemporaryDir config;
    if (!config.isValid() || !qputenv("XDG_CONFIG_HOME", QFile::encodeName(config.path())))
        return 1;

    QFile stamp(config.filePath(QStringLiteral("slate/welcome-done")));
    if (FirstRun::welcomeStamp() != stamp.fileName() || stamp.exists())
        return 1;

    if (!FirstRun::markWelcomeDone() || !FirstRun::markWelcomeDone())
        return 1;

    if (!stamp.open(QIODevice::ReadOnly) || stamp.readAll() != "done\n")
        return 1;

    return QFile::exists(FirstRun::recoveryStamp()) ? 1 : 0;
}
