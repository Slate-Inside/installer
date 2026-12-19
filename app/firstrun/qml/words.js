// Words of the welcome after the first sign-in: English, French, Spanish,
// German, Brazilian Portuguese and Italian. The
// pages read them through t(); new Welcome steps have English and French
// translations. Other languages fall back to English for these steps.
//
//   import "words.js" as W
//   Text { text: W.t(page.lang, "heading") }
//
// No key here is called "title", "text", "description", "detail",
// "errorText" or "placeholderText". tests/test_i18n.py sweeps every .qml
// and .js of this folder for those names followed by a literal, because
// that is a string going on the screen without passing through t(); a
// table key spelled like one of them would be read as exactly that
// defect. Same rule as the branding's strings.js.
.pragma library

var words = {
    en: {
        heading: "Write down your recovery key",
        why: "Your disk is encrypted. If you forget its password or move the disk to "
             + "another PC, this key is the only way to open it. Keep it somewhere other "
             + "than this PC.",
        copy: "Copy",
        copied: "Copied",
        save: "Save a copy…",
        savedBox: "I saved my recovery key",
        done: "Done",
        later: "Later",
        copySaveError: "Couldn’t save a copy of the recovery key.",
        fileKind: "Text file (*.txt)"
    },
    fr: {
        heading: "Notez votre clé de récupération",
        why: "Votre disque est chiffré. Si vous oubliez son mot de passe ou si vous "
             + "déplacez le disque dans un autre PC, cette clé est le seul moyen de "
             + "l'ouvrir. Gardez-la ailleurs que sur ce PC.",
        copy: "Copier",
        copied: "Copiée",
        save: "Enregistrer une copie…",
        savedBox: "J'ai noté ma clé de récupération",
        done: "Terminé",
        later: "Plus tard",
        copySaveError: "Impossible d’enregistrer une copie de la clé de récupération.",
        fileKind: "Fichier texte (*.txt)"
    },
    es: {
        heading: "Anota tu clave de recuperación",
        why: "Tu disco está cifrado. Si olvidas su contraseña o pasas el disco a otro "
             + "PC, esta clave es la única forma de abrirlo. Guárdala en otro lugar que "
             + "no sea este PC.",
        copy: "Copiar",
        copied: "Copiada",
        save: "Guardar una copia…",
        savedBox: "Guardé mi clave de recuperación",
        done: "Listo",
        later: "Más tarde",
        copySaveError: "No se pudo guardar una copia de la clave de recuperación.",
        fileKind: "Archivo de texto (*.txt)"
    },
    de: {
        heading: "Notieren Sie Ihren Wiederherstellungsschlüssel",
        why: "Ihr Datenträger ist verschlüsselt. Wenn Sie sein Kennwort vergessen oder den "
             + "Datenträger in einen anderen PC einbauen, ist dieser Schlüssel die einzige "
             + "Möglichkeit, ihn zu öffnen. Bewahren Sie ihn nicht auf diesem PC auf.",
        copy: "Kopieren",
        copied: "Kopiert",
        save: "Kopie speichern…",
        savedBox: "Ich habe meinen Wiederherstellungsschlüssel gespeichert",
        done: "Fertig",
        later: "Später",
        copySaveError: "Eine Kopie des Wiederherstellungsschlüssels konnte nicht gespeichert werden.",
        fileKind: "Textdatei (*.txt)"
    },
    pt_BR: {
        heading: "Anote sua chave de recuperação",
        why: "Seu disco está criptografado. Se você esquecer a senha ou levar o disco para "
             + "outro PC, esta chave é a única forma de abri-lo. Guarde-a em outro lugar "
             + "que não seja este PC.",
        copy: "Copiar",
        copied: "Copiada",
        save: "Salvar uma cópia…",
        savedBox: "Salvei minha chave de recuperação",
        done: "Concluído",
        later: "Mais tarde",
        copySaveError: "Não foi possível salvar uma cópia da chave de recuperação.",
        fileKind: "Arquivo de texto (*.txt)"
    },
    it: {
        heading: "Annota la chiave di ripristino",
        why: "Il disco è crittografato. Se dimentichi la password o sposti il disco su un "
             + "altro PC, questa chiave è l'unico modo per aprirlo. Conservala in un posto "
             + "diverso da questo PC.",
        copy: "Copia",
        copied: "Copiata",
        save: "Salva una copia…",
        savedBox: "Ho salvato la chiave di ripristino",
        done: "Fatto",
        later: "Più tardi",
        copySaveError: "Non è stato possibile salvare una copia della chiave di ripristino.",
        fileKind: "File di testo (*.txt)"
    },
    uk: {
        heading: "Запишіть свій ключ відновлення",
        why: "Ваш диск зашифровано. Якщо ви забудете пароль або перенесете диск на інший ПК, цей ключ — єдиний спосіб відкрити його. Зберігайте його окремо від цього ПК.",
        copy: "Копіювати",
        copied: "Скопійовано",
        save: "Зберегти копію…",
        savedBox: "Я зберіг(ла) ключ відновлення",
        done: "Готово",
        later: "Пізніше",
        copySaveError: "Не вдалося зберегти копію ключа відновлення.",
        fileKind: "Текстовий файл (*.txt)"
    },
    ru: {
        heading: "Запишите ключ восстановления",
        why: "Ваш диск зашифрован. Если вы забудете его пароль или перенесёте диск на "
             + "другой ПК, этот ключ — единственный способ открыть его. Храните его "
             + "не на этом ПК.",
        copy: "Копировать",
        copied: "Скопировано",
        save: "Сохранить копию…",
        savedBox: "Я сохранил(а) ключ восстановления",
        done: "Готово",
        later: "Позже",
        fileKind: "Текстовый файл (*.txt)",
        copySaveError: "Не удалось сохранить копию ключа восстановления."
    }
};

var welcomeWords = {
    en: {
        welcomeHeading: "Welcome to Slate",
        welcomeBody: "Let’s finish setting up your PC. You can check for drivers and updates, install apps, set up a Slate account, and choose how your desktop looks.",
        driversHeading: "Drivers",
        driversBody: "Check for optional drivers for your hardware, such as your graphics card.",
        updatesHeading: "Updates",
        updatesBody: "Check for updates to keep your PC secure and up to date.",
        appsHeading: "Apps",
        appsBody: "Open the Store to find and install apps.",
        accountHeading: "Slate account",
        accountBody: "Open Settings to sign in or create a Slate account.",
        lookHeading: "Make Slate yours",
        lookBody: "Choose light or dark mode and a Windows 11 or Windows 10 look in Settings.",
        helpHeading: "Get help",
        helpBody: "Find guides in the handbook or ask the Slate community on Discord.",
        helpDiscord: "Join the Slate Discord",
        helpWebsite: "Visit the Slate website",
        helpHandbook: "Read the handbook",
        openSettings: "Open Settings",
        openStore: "Open the Store",
        welcomeBack: "Back",
        welcomeNext: "Next",
        welcomeSkip: "Skip",
        welcomeSkipAll: "Skip all",
        welcomeFinish: "Finish",
        welcomeSaveError: "Couldn’t save your progress. Please try again.",
        welcomeOpenError: "Couldn’t open that destination."
    },
    fr: {
        welcomeHeading: "Bienvenue dans Slate",
        welcomeBody: "Terminons la configuration de votre PC. Vous pouvez rechercher des pilotes et des mises à jour, installer des applications, configurer un compte Slate et choisir l’apparence de votre bureau.",
        driversHeading: "Pilotes",
        driversBody: "Recherchez des pilotes facultatifs pour votre matériel, par exemple pour votre carte graphique.",
        updatesHeading: "Mises à jour",
        updatesBody: "Recherchez les mises à jour pour protéger votre PC et le maintenir à jour.",
        appsHeading: "Applications",
        appsBody: "Ouvrez la boutique pour trouver et installer des applications.",
        accountHeading: "Compte Slate",
        accountBody: "Ouvrez les paramètres pour vous connecter ou créer un compte Slate.",
        lookHeading: "Personnalisez Slate",
        lookBody: "Choisissez le mode clair ou sombre et une apparence Windows 11 ou Windows 10 dans les paramètres.",
        helpHeading: "Obtenir de l’aide",
        helpBody: "Consultez les guides du manuel ou posez vos questions à la communauté Slate sur Discord.",
        helpDiscord: "Rejoindre le serveur Discord de Slate",
        helpWebsite: "Visiter le site de Slate",
        helpHandbook: "Lire le manuel",
        openSettings: "Ouvrir les paramètres",
        openStore: "Ouvrir la boutique",
        welcomeBack: "Retour",
        welcomeNext: "Suivant",
        welcomeSkip: "Passer",
        welcomeSkipAll: "Tout passer",
        welcomeFinish: "Terminer",
        welcomeSaveError: "Impossible d’enregistrer votre progression. Réessayez.",
        welcomeOpenError: "Impossible d’ouvrir cette destination."
    },
    uk: {
        welcomeHeading: "Ласкаво просимо до Slate",
        welcomeBody: "Завершімо налаштування вашого ПК. Ви можете перевірити драйвери й оновлення, встановити програми, налаштувати обліковий запис Slate та обрати вигляд стільниці.",
        driversHeading: "Драйвери",
        driversBody: "Перевірте наявність додаткових драйверів для вашого обладнання, наприклад для відеокарти.",
        updatesHeading: "Оновлення",
        updatesBody: "Перевірте наявність оновлень, щоб ваш ПК залишався захищеним і актуальним.",
        appsHeading: "Програми",
        appsBody: "Відкрийте Крамницю, щоб знайти та встановити програми.",
        accountHeading: "Обліковий запис Slate",
        accountBody: "Відкрийте Параметри, щоб увійти або створити обліковий запис Slate.",
        lookHeading: "Зробіть Slate своїм",
        lookBody: "Оберіть світлу або темну тему та вигляд у стилі Windows 11 або Windows 10 у Параметрах.",
        helpHeading: "Допомога",
        helpBody: "Знаходьте посібники в довіднику або запитуйте спільноту Slate у Discord.",
        helpDiscord: "Приєднатися до Discord Slate",
        helpWebsite: "Відвідати сайт Slate",
        helpHandbook: "Читати довідник",
        openSettings: "Відкрити Параметри",
        openStore: "Відкрити Крамницю",
        welcomeBack: "Назад",
        welcomeNext: "Далі",
        welcomeSkip: "Пропустити",
        welcomeSkipAll: "Пропустити все",
        welcomeFinish: "Завершити",
        welcomeSaveError: "Не вдалося зберегти поступ. Спробуйте ще раз.",
        welcomeOpenError: "Не вдалося відкрити це призначення."
    },
    ru: {
        welcomeHeading: "Добро пожаловать в Slate",
        welcomeBody: "Завершим настройку вашего ПК. Вы можете проверить драйверы и обновления, установить программы, настроить учётную запись Slate и выбрать оформление рабочего стола.",
        driversHeading: "Драйверы",
        driversBody: "Проверьте наличие дополнительных драйверов для вашего оборудования, например для видеокарты.",
        updatesHeading: "Обновления",
        updatesBody: "Проверьте наличие обновлений, чтобы ваш ПК оставался защищённым и актуальным.",
        appsHeading: "Программы",
        appsBody: "Откройте Магазин, чтобы находить и устанавливать программы.",
        accountHeading: "Учётная запись Slate",
        accountBody: "Откройте Параметры, чтобы войти или создать учётную запись Slate.",
        lookHeading: "Сделайте Slate своим",
        lookBody: "Выберите светлую или тёмную тему и оформление в стиле Windows 11 или Windows 10 в Параметрах.",
        helpHeading: "Помощь",
        helpBody: "Ищите руководства в справочнике или задавайте вопросы сообществу Slate в Discord.",
        helpDiscord: "Присоединиться к Discord Slate",
        helpWebsite: "Посетить сайт Slate",
        helpHandbook: "Читать справочник",
        openSettings: "Открыть Параметры",
        openStore: "Открыть Магазин",
        welcomeBack: "Назад",
        welcomeNext: "Далее",
        welcomeSkip: "Пропустить",
        welcomeSkipAll: "Пропустить все",
        welcomeFinish: "Завершить",
        welcomeSaveError: "Не удалось сохранить прогресс. Попробуйте ещё раз.",
        welcomeOpenError: "Не удалось открыть этот раздел."
    }
};

// The word for key in lang, falling back to English rather than showing
// the key name: a missing translation must read as a sentence, not as
// "heading". tst_firstrun.qml is what keeps the two tables level.
function t(lang, key) {
    var table = words[lang] || words.en;
    if (table[key] !== undefined)
        return table[key];
    var welcome = welcomeWords[lang] || welcomeWords.en;
    if (welcome[key] !== undefined)
        return welcome[key];
    return words.en[key] || welcomeWords.en[key] || "";
}

function keys(lang) {
    return Object.keys(words[lang] || {}).concat(Object.keys(welcomeWords[lang] || {})).sort();
}

function languages() {
    return Object.keys(words).sort();
}
