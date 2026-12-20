# SlateOS installer

> **SlateOS is a fork of [Raye Linux](https://github.com/Raye-Linux) 2.0.** This repository comes from [Raye-Linux/installer](https://github.com/Raye-Linux/installer), renamed and restyled for SlateOS (grey accent, SlateOS logo). Raye Linux's copyright notices and licences are kept as they were; SlateOS's own changes are under the same licences.

Everything between the USB stick and the first desktop: the setup that
starts when the stick boots (language, keyboard, install or try), the
installer pages (network, disk, account, progress, done), the scripts the
install runs, and the welcome shown after the first sign-in. The installer
is [Calamares](https://calamares.io) with Slate's pages and look.

- `etc/calamares/` the Calamares settings and the Slate branding
- `qml/`, `app/` the setup and welcome screens
- `usr/` scripts and job modules installed on the live system
- `tests/` the tests

## Build and test

    cmake -S . -B out && cmake --build out && ctest --test-dir out --output-on-failure

To build the packages: `dpkg-buildpackage -b -us -uc`. `VERSION` mirrors
the one in the iso repository; a test keeps the two equal.

## License

GPL-3.0-or-later (`LICENSE`), artwork CC BY-SA 4.0.

## Links

- Website: https://slateinside.com
- Discord: https://www.slateinside.com/discord (questions, bug reports, news)
