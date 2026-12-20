cmake_minimum_required(VERSION 3.20)

project(th07 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

find_package(PkgConfig REQUIRED)
pkg_check_modules(SDL2 REQUIRED IMPORTED_TARGET sdl2>=2.0.16)
pkg_check_modules(SDL2_ttf REQUIRED IMPORTED_TARGET SDL2_ttf>=2.0.18)
pkg_check_modules(SDL2_image REQUIRED IMPORTED_TARGET SDL2_image)
pkg_check_modules(GLES REQUIRED IMPORTED_TARGET glesv2)

set(SOURCES
    src/AnmManager.cpp
    src/AnmVm.cpp
    src/AsciiManager.cpp
    src/BombData.cpp
    src/BulletManager.cpp
    src/Chain.cpp
    src/Controller.cpp
    src/EclManager.cpp
    src/EffectManager.cpp
    src/Ending.cpp
    src/EnglishTranslation.cpp
    src/EnemyEclInstr.cpp
    src/EnemyManager.cpp
    src/FileSystem.cpp
    src/GameErrorContext.cpp
    src/GameManager.cpp
    src/GameWindow.cpp
    src/Gui.cpp
    src/ItemManager.cpp
    src/MainMenu.cpp
    src/MidiOutput.cpp
    src/MusicRoom.cpp
    src/Player.cpp
    src/ReplayManager.cpp
    src/ResultScreen.cpp
    src/Rng.cpp
    src/ScreenEffect.cpp
    src/SoundPlayer.cpp
    src/Stage.cpp
    src/Supervisor.cpp
    src/TextHelper.cpp
    src/main.cpp
    src/graphics/Gles.cpp
    src/pbg4/Lzss.cpp
    src/pbg4/Pbg4Archive.cpp
    src/pbg4/Pbg4File.cpp
    src/utils.cpp
)

add_executable(th07 ${SOURCES})

target_include_directories(th07 PRIVATE src src/pbg4)

# The source includes <SDL2/SDL.h>. With a custom SDL2 prefix the imported target's
# include directory is <prefix>/include/SDL2, so also expose its parent.
foreach(SDL2_TARGET PkgConfig::SDL2 PkgConfig::SDL2_ttf PkgConfig::SDL2_image)
    get_target_property(SDL2_TARGET_INCLUDE_DIRS ${SDL2_TARGET} INTERFACE_INCLUDE_DIRECTORIES)
    if(SDL2_TARGET_INCLUDE_DIRS)
        foreach(SDL2_INCLUDE_DIR ${SDL2_TARGET_INCLUDE_DIRS})
            get_filename_component(SDL2_PARENT_INCLUDE "${SDL2_INCLUDE_DIR}" DIRECTORY)
            target_include_directories(th07 PRIVATE "${SDL2_PARENT_INCLUDE}")
        endforeach()
    endif()
endforeach()

target_link_libraries(th07 PRIVATE PkgConfig::SDL2 PkgConfig::SDL2_ttf PkgConfig::SDL2_image PkgConfig::GLES)

# Keep the C++ runtime out of the package where possible; the H700 images may
# not carry a matching libstdc++.
if(UNIX AND NOT APPLE)
    target_link_options(th07 PRIVATE -static-libstdc++ -static-libgcc)
endif()
