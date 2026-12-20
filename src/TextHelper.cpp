#include "TextHelper.hpp"

#include <SDL2/SDL_surface.h>
#include <SDL2/SDL_ttf.h>
#include <cmath>

#include "GameErrorContext.hpp"
#include "Supervisor.hpp"
#include "graphics/ZunGraphics.hpp"
#include "inttypes.hpp"

static TTF_Font *g_Font = nullptr;

// Prefer the original MS Gothic when the user supplies it, then fall back to the
// bundled OFL-licensed Noto Sans JP. On NextUI/muOS there is no system MS Gothic.
static TTF_Font *OpenGameFont(i32 pointSize)
{
    static const char *fontPaths[] = {
        "msgothic.ttc",
        "NotoSansJP-Regular.ttf",
        "NotoSansJP-Regular.otf",
        nullptr,
    };

    for (i32 i = 0; fontPaths[i] != nullptr; i++)
    {
        TTF_Font *font = TTF_OpenFont(fontPaths[i], pointSize);
        if (font != nullptr)
        {
            return font;
        }
    }
    return nullptr;
}

// stolen from
// https://stackoverflow.com/questions/3404199/how-to-find-out-the-encoding-of-a-file-c-sharp/3404317#3404317
bool IsUtf8(const char *string)
{
    i32 charByteCounter = 1;
    unsigned char curByte;

    size_t len = strlen(string);
    for (size_t i = 0; i < len; i++)
    {
        curByte = string[i];
        if (charByteCounter == 1)
        {
            if (curByte >= 0x80)
            {
                while (((curByte <<= 1) & 0x80) != 0)
                {
                    charByteCounter++;
                }
                if (charByteCounter == 1 || charByteCounter > 6)
                {
                    return false;
                }
            }
        }
        else
        {
            if ((curByte & 0xC0) != 0x80)
            {
                return false;
            }
            charByteCounter--;
        }
    }
    if (charByteCounter > 1)
    {
        return false;
    }

    return true;
}

TextHelper::TextHelper()
{
    this->buffer = NULL;
    this->width = 0;
    this->height = 0;
}

TextHelper::~TextHelper()
{
    ReleaseBuffer();
}

bool TextHelper::ReleaseBuffer()
{
    if (this->buffer)
    {
        SDL_FreeSurface(this->buffer);
        this->buffer = NULL;
        this->width = 0;
        this->height = 0;
        return true;
    }
    return false;
}

bool TextHelper::AllocateBuffer(i32 width, i32 height)
{
    ReleaseBuffer();
    this->buffer = SDL_CreateRGBSurfaceWithFormat(0, width, height, 32, SDL_PIXELFORMAT_RGBA32);
    if (!this->buffer)
    {
        return false;
    }
    SDL_FillRect(this->buffer, NULL, 0);
    this->width = width;
    this->height = height;
    return true;
}

bool TextHelper::InvertAlpha(i32 x, i32 y, i32 spriteWidth, i32 fontHeight, i32 param5)
{
    i32 doubleArea = spriteWidth * fontHeight * 2;
    if (doubleArea == 0 || !this->buffer)
    {
        return false;
    }

    SDL_LockSurface(this->buffer);
    u8 *pixels = (u8 *)this->buffer->pixels;
    i32 pitch = this->buffer->pitch;

    for (i32 py = 0; py < fontHeight; py++)
    {
        for (i32 px = 0; px < spriteWidth; px++)
        {
            u8 *p = &pixels[(py + y) * pitch + (px + x) * 4];
            u8 r = p[0];
            u8 g = p[1];
            u8 b = p[2];
            u8 a = p[3];

            if (a > 0)
            {
                i32 i = (py * spriteWidth + px) * 2;

                if (!param5)
                {
                    if (r >= b)
                    {
                        r = r - (r * i * 2) / doubleArea / 3;
                        g = g - (g * i * 2) / doubleArea / 3;
                    }
                    else
                    {
                        b = b - (b * i) / doubleArea / 2;
                        g = g - (g * i) / doubleArea / 2;
                    }
                }
                else
                {
                    if (r >= b)
                    {
                        r = r - (r * i) / doubleArea / 4;
                        g = g - (g * i) / doubleArea / 4;
                    }
                    else
                    {
                        b = b - (b * i) / doubleArea / 4;
                        g = g - (g * i) / doubleArea / 4;
                    }
                }

                p[0] = r;
                p[1] = g;
                p[2] = b;
                p[3] = a;
            }
            else
            {
                p[0] = 0;
                p[1] = 0;
                p[2] = 0;
                p[3] = 0;
            }
        }
    }

    SDL_UnlockSurface(this->buffer);
    return true;
}

bool TextHelper::CopyTextToTexture(i32 yPos, i32 spriteWidth, i32 srcY, i32 srcHeight,
                                   i32 dstHeight, GfxTextureHandle outTexture)
{
    if (spriteWidth <= 0 || srcHeight <= 0 || dstHeight <= 0)
    {
        return false;
    }
    SDL_Surface *outSurface =
        SDL_CreateRGBSurfaceWithFormat(0, spriteWidth, dstHeight, 32, SDL_PIXELFORMAT_RGBA32);
    if (!outSurface)
    {
        return false;
    }
    SDL_FillRect(outSurface, NULL, 0);

    SDL_Rect srcRect;
    srcRect.x = 0;
    srcRect.y = srcY;
    srcRect.w = this->width;
    srcRect.h = srcHeight;
    if (srcRect.y < 0)
    {
        srcRect.h += srcRect.y;
        srcRect.y = 0;
    }
    if (srcRect.w > this->width)
    {
        srcRect.w = this->width;
    }
    if (srcRect.y > this->height)
    {
        srcRect.y = this->height;
    }
    if (srcRect.h > this->height - srcRect.y)
    {
        srcRect.h = this->height - srcRect.y;
    }
    if (srcRect.w <= 0 || srcRect.h <= 0)
    {
        SDL_FreeSurface(outSurface);
        return false;
    }

    SDL_Rect dstRect;
    dstRect.x = 0;
    dstRect.y = 0;
    dstRect.w = spriteWidth;
    dstRect.h = dstHeight;

    SDL_SoftStretchLinear(this->buffer, &srcRect, outSurface, &dstRect);

    g_Supervisor.gfxDevice->BindTexture(outTexture);
    g_Supervisor.gfxDevice->SetTextureSubImage(0, yPos, outSurface->w, dstHeight,
                                               outSurface->pixels);
    SDL_FreeSurface(outSurface);
    return true;
}

ZunResult TextHelper::CreateTextBuffer()
{
    if (TTF_Init() < 0)
    {
        g_GameErrorContext.Log("TTF_Init fail : %s\n", TTF_GetError());
        return ZUN_ERROR;
    }

    g_Font = OpenGameFont(10);
    if (!g_Font)
    {
        g_GameErrorContext.Log("TTF_OpenFont fail : %s\n", TTF_GetError());
        return ZUN_ERROR;
    }
    TTF_SetFontStyle(g_Font, TTF_STYLE_BOLD);
    return ZUN_SUCCESS;
}

void TextHelper::ReleaseTextBuffer()
{
    TTF_CloseFont(g_Font);
    g_Font = nullptr;
    TTF_Quit();
}

void TextHelper::RenderTextToTextureBold(i32 xPos, i32 yPos, i32 spriteWidth, i32 spriteHeight,
                                         i32 fontHeight, i32 fontWidth, u32 textColor,
                                         u32 outlineType, char *string, GfxTextureHandle outTexture,
                                         f32 horizontalScale)
{
    // One step smaller than the old 28 px size: Noto Sans JP at 28 px was wider
    // than the original text boxes and made translated lines spill over the width.
    i32 fontSize = fontHeight * 2 - 4;
    if (fontSize <= 0)
    {
        return;
    }
    if (horizontalScale <= 0.0f)
    {
        horizontalScale = 1.0f;
    }

    if (!g_Font)
    {
        g_Font = OpenGameFont(10);
        if (!g_Font)
        {
            g_GameErrorContext.Fatal("TTF_OpenFont fail : %s\n", TTF_GetError());
            return;
        }
        TTF_SetFontStyle(g_Font, TTF_STYLE_BOLD);
    }

    TTF_SetFontSize(g_Font, fontSize);

    char *convStr = string;
    bool needsFree = false;
    if (!IsUtf8(string))
    {
        char *tmp = SDL_iconv_string("UTF-8", "SHIFT_JIS", string, SDL_strlen(string) + 1);
        if (tmp)
        {
            convStr = tmp;
            needsFree = true;
        }
    }

    SDL_Color white = {255, 255, 255, 255};
    SDL_Surface *textSurf = TTF_RenderUTF8_Blended(g_Font, convStr, white);
    if (needsFree)
    {
        SDL_free(convStr);
    }
    if (!textSurf)
    {
        return;
    }

    const i32 topPad = 4;
    const i32 bottomPad = 8;
    // The text buffer is squared off at 2x horizontal resolution before being
    // stretched into the sprite. A horizontalScale below 1 uses a wider source
    // buffer so the glyphs are compressed horizontally in the final texture
    // (used for dialogue lines, whose sprite is only 320 px wide).
    i32 dWidth = (i32)ceilf((f32)spriteWidth * 2.0f / horizontalScale);
    i32 dHeight = textSurf->h + topPad + bottomPad;
    const i32 maxBufferWidth = (horizontalScale < 1.0f) ? 2048 : 1024;
    if (dWidth > maxBufferWidth)
    {
        dWidth = maxBufferWidth;
    }
    if (dHeight > 128)
    {
        dHeight = 128;
    }
    if (dWidth <= 0 || dHeight <= 0)
    {
        SDL_FreeSurface(textSurf);
        return;
    }
    TextHelper textHelper;
    if (!textHelper.AllocateBuffer(dWidth, dHeight))
    {
        SDL_FreeSurface(textSurf);
        return;
    }

    SDL_SetSurfaceBlendMode(textSurf, SDL_BLENDMODE_BLEND);

    const i32 xBasePx = (i32)lroundf((f32)xPos * 2.0f / horizontalScale);
    SDL_SetSurfaceColorMod(textSurf, 0, 0, 0);
    SDL_Rect dstRect;
    if (outlineType != 0xffffffff)
    {
        i32 dx[4] = {4, 0, 2, 2};
        i32 dy[4] = {2, 2, 0, 4};
        for (i32 i = 0; i < 4; i++)
        {
            dstRect = {xBasePx + dx[i], topPad + dy[i], textSurf->w, textSurf->h};
            SDL_BlitSurface(textSurf, NULL, textHelper.buffer, &dstRect);
        }
    }
    else
    {
        i32 dx[4] = {3, 1, 2, 2};
        i32 dy[4] = {2, 2, 1, 3};
        for (i32 i = 0; i < 4; i++)
        {
            dstRect = {xBasePx + dx[i], topPad + dy[i], textSurf->w, textSurf->h};
            SDL_BlitSurface(textSurf, NULL, textHelper.buffer, &dstRect);
        }
    }

    u8 r = (textColor >> 16) & 0xFF;
    u8 g = (textColor >> 8) & 0xFF;
    u8 b_col = textColor & 0xFF;
    SDL_SetSurfaceColorMod(textSurf, r, g, b_col);
    dstRect = {xBasePx + 2, topPad, textSurf->w, textSurf->h};
    SDL_BlitSurface(textSurf, NULL, textHelper.buffer, &dstRect);

    SDL_FreeSurface(textSurf);

    // The old blit cropped to the top 30 rows of a 36-row buffer while Noto's
    // 28 px line box is 41 px tall, cutting off descenders and the lower half of
    // glyphs. Find the painted glyph box and scale the full box into the 17-row
    // text slot at half resolution (matching the horizontal 2x -> 1x scale).
    i32 bboxTop = dHeight;
    i32 bboxBottom = -1;
    if (SDL_LockSurface(textHelper.buffer) == 0)
    {
        u8 *pixels = (u8 *)textHelper.buffer->pixels;
        i32 pitch = textHelper.buffer->pitch;
        for (i32 y = 0; y < dHeight; y++)
        {
            u8 *row = pixels + y * pitch;
            for (i32 x = 0; x < dWidth; x++)
            {
                if (row[x * 4 + 3] != 0)
                {
                    if (y < bboxTop)
                    {
                        bboxTop = y;
                    }
                    if (y > bboxBottom)
                    {
                        bboxBottom = y;
                    }
                    break;
                }
            }
        }
        SDL_UnlockSurface(textHelper.buffer);
    }

    i32 dstRows = (fontWidth > 0 ? fontWidth : 15) + 2;
    i32 srcHeight = dstRows * 2;
    i32 srcY = 0;
    if (bboxBottom >= bboxTop)
    {
        i32 contentHeight = bboxBottom - bboxTop + 1;
        if (contentHeight > srcHeight)
        {
            srcHeight = contentHeight;
        }
        i32 center = (bboxTop + bboxBottom + 1) / 2;
        srcY = center - srcHeight / 2;
    }
    else
    {
        srcY = (dHeight - srcHeight) / 2;
    }
    if (srcHeight > dHeight)
    {
        srcHeight = dHeight;
    }
    if (srcY < 0)
    {
        srcY = 0;
    }
    if (srcY + srcHeight > dHeight)
    {
        srcY = dHeight - srcHeight;
    }
    if (srcY < 0)
    {
        srcY = 0;
    }

    textHelper.InvertAlpha(0, 0, dWidth, dHeight, (u32)(outlineType == 0xffffffff));
    textHelper.CopyTextToTexture(yPos, spriteWidth, srcY, srcHeight, dstRows, outTexture);
}

i32 TextHelper::GetLogicalStringWidth(const char *str)
{
    if (!IsUtf8(str))
    {
        return strlen(str);
    }

    i32 width = 0;
    while (*str)
    {
        if ((*str & 0x80) == 0)
        {
            width += 1;
            str += 1;
        }
        else if ((*str & 0xE0) == 0xC0)
        {
            width += 2;
            str += 2;
        }
        else if ((*str & 0xF0) == 0xE0)
        {
            width += 2;
            str += 3;
        }
        else if ((*str & 0xF8) == 0xF0)
        {
            width += 2;
            str += 4;
        }
        else
        {
            str++;
        }
    }
    return width;
}
