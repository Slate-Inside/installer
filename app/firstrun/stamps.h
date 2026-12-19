// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <QDir>
#include <QFileInfo>
#include <QSaveFile>
#include <QStandardPaths>

namespace FirstRun {

inline QString configPath()
{
    const QString config = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation);
    return (config.isEmpty() ? QDir::homePath() + QStringLiteral("/.config") : config);
}

inline QString recoveryStamp()
{
    return configPath() + QStringLiteral("/slate-first-run");
}

inline QString welcomeStamp()
{
    return configPath() + QStringLiteral("/slate/welcome-done");
}

inline bool writeStamp(const QString &path, const QByteArray &contents)
{
    if (!QDir().mkpath(QFileInfo(path).path()))
        return false;
    QSaveFile stamp(path);
    return stamp.open(QIODevice::WriteOnly)
        && stamp.write(contents) == contents.size() && stamp.commit();
}

inline bool markWelcomeDone()
{
    return writeStamp(welcomeStamp(), "done\n");
}

} // namespace FirstRun
