#pragma once

#include "inttypes.hpp"

// The game renders at 640x480. The output window can be any size (640x480, 720x480,
// 720x720, 1280x720, ...), so the game area is letterboxed/pillarboxed inside it.
struct ViewportGeometry
{
    i32 windowWidth;
    i32 windowHeight;
    i32 x;
    i32 y;
    i32 width;
    i32 height;
    f32 scaleX;
    f32 scaleY;
};

inline ViewportGeometry CalculateGameViewport(i32 windowWidth, i32 windowHeight, i32 gameWidth = 640,
                                              i32 gameHeight = 480)
{
    if (windowWidth <= 0)
    {
        windowWidth = gameWidth;
    }
    if (windowHeight <= 0)
    {
        windowHeight = gameHeight;
    }

    ViewportGeometry geometry = {};
    geometry.windowWidth = windowWidth;
    geometry.windowHeight = windowHeight;

    const f32 gameAspect = (f32)gameWidth / (f32)gameHeight;
    const f32 windowAspect = (f32)windowWidth / (f32)windowHeight;

    if (windowAspect > gameAspect)
    {
        // Wider than 4:3: pillarbox.
        geometry.height = windowHeight;
        geometry.width = (i32)(windowHeight * gameAspect + 0.5f);
        geometry.x = (windowWidth - geometry.width) / 2;
        geometry.y = 0;
    }
    else
    {
        // Narrower than 4:3: letterbox.
        geometry.width = windowWidth;
        geometry.height = (i32)(windowWidth / gameAspect + 0.5f);
        geometry.x = 0;
        geometry.y = (windowHeight - geometry.height) / 2;
    }

    geometry.scaleX = (f32)geometry.width / (f32)gameWidth;
    geometry.scaleY = (f32)geometry.height / (f32)gameHeight;
    return geometry;
}
