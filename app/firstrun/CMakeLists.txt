# slate-first-run: the welcome after the first sign-in (see main.cpp for
# what it replaces). The QML files are built into the binary, so the
# package ships one file in /usr/bin and nothing else of its own; the look
# comes from the installed org.slate.setup at run time.
find_package(Qt6 6.8 REQUIRED COMPONENTS Gui Qml Quick)

qt_add_executable(slate-first-run main.cpp)
set_target_properties(slate-first-run PROPERTIES AUTOMOC ON)
target_link_libraries(slate-first-run PRIVATE Qt6::Gui Qt6::Qml Qt6::Quick)
# Every .qml and .js of qml/ goes in here, named. The page is also
# loaded straight from the source folder by tests/ui/tst_firstrun.qml, so
# a file left out of this list is found by every test and missing from
# the binary: debian/test_slate_paths.py compares the two.
qt_add_resources(slate-first-run "firstrun"
    PREFIX /slate/firstrun
    BASE qml
    FILES qml/Main.qml qml/RecoveryKeyPage.qml qml/WelcomePage.qml qml/words.js)
install(TARGETS slate-first-run RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})

if(BUILD_TESTING)
    add_executable(tst_welcome_stamp tst_welcome_stamp.cpp)
    target_link_libraries(tst_welcome_stamp PRIVATE Qt6::Core)
    add_test(NAME welcome-stamp COMMAND tst_welcome_stamp)

    find_package(Qt6 6.8 REQUIRED COMPONENTS Test)
    qt_add_executable(firstrun-test-app main.cpp)
    set_target_properties(firstrun-test-app PROPERTIES AUTOMOC ON)
    target_link_libraries(firstrun-test-app PRIVATE Qt6::Gui Qt6::Qml Qt6::Quick)
    qt_add_resources(firstrun-test-app "firstrun_test"
        PREFIX /slate/firstrun BASE tests FILES tests/Main.qml)

    add_executable(tst_recovery tests/tst_recovery.cpp)
    set_target_properties(tst_recovery PROPERTIES AUTOMOC ON)
    target_link_libraries(tst_recovery PRIVATE Qt6::Test)
    add_dependencies(tst_recovery firstrun-test-app)
    add_test(NAME first-run-recovery COMMAND tst_recovery)
endif()
