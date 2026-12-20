#include "FileSystem.hpp"

#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "GameErrorContext.hpp"
#include "Supervisor.hpp"
#include "pbg4/Pbg4Archive.hpp"

u32 g_LastFileSize;

namespace
{
u8 *ReadWholeFileRaw(const char *path, u32 *outSize)
{
    FILE *file = fopen(path, "rb");
    if (!file)
    {
        return NULL;
    }
    if (fseek(file, 0, SEEK_END) != 0)
    {
        fclose(file);
        return NULL;
    }
    long size = ftell(file);
    if (size < 0)
    {
        fclose(file);
        return NULL;
    }
    if (fseek(file, 0, SEEK_SET) != 0)
    {
        fclose(file);
        return NULL;
    }
    u32 fsize = (u32)size;
    u8 *buf = (u8 *)malloc(fsize ? fsize : 1);
    if (!buf)
    {
        fclose(file);
        return NULL;
    }
    if (fsize && fread(buf, 1, fsize, file) != fsize)
    {
        free(buf);
        fclose(file);
        return NULL;
    }
    fclose(file);
    *outSize = fsize;
    return buf;
}

bool HasParentTraversal(const char *path)
{
    if (!path)
    {
        return false;
    }
    const char *p = path;
    while (*p)
    {
        while (*p == '/' || *p == '\\')
        {
            p++;
        }
        const char *start = p;
        while (*p && *p != '/' && *p != '\\')
        {
            p++;
        }
        if (p - start == 2 && start[0] == '.' && start[1] == '.')
        {
            return true;
        }
    }
    return false;
}
} // namespace

u8 *FileSystem::OpenEnglishFile(const char *filepath)
{
    if (!filepath || filepath[0] == '\0' || HasParentTraversal(filepath))
    {
        return NULL;
    }
    const char *relative = filepath;
    while (*relative == '/' || *relative == '\\')
    {
        relative++;
    }
    if (*relative == '\0')
    {
        return NULL;
    }

    char candidate[512];
    int written = snprintf(candidate, sizeof(candidate), "english/%s", relative);
    if (written > 0 && written < (int)sizeof(candidate))
    {
        u32 fsize = 0;
        u8 *buf = ReadWholeFileRaw(candidate, &fsize);
        if (buf)
        {
            g_LastFileSize = fsize;
            return buf;
        }
    }

    // Also accept basename-only override files (TH06 convention).
    const char *base = relative;
    for (const char *p = relative; *p; p++)
    {
        if (*p == '/' || *p == '\\')
        {
            base = p + 1;
        }
    }
    if (base != relative && base[0] != '\0')
    {
        written = snprintf(candidate, sizeof(candidate), "english/%s", base);
        if (written > 0 && written < (int)sizeof(candidate))
        {
            u32 fsize = 0;
            u8 *buf = ReadWholeFileRaw(candidate, &fsize);
            if (buf)
            {
                g_LastFileSize = fsize;
                return buf;
            }
        }
    }
    return NULL;
}

u8 *FileSystem::OpenFile(const char *filepath, i32 isExternalResource)
{
    FILE *file;
    u8 *buf;
    u32 fsize;
    const char *filename;

    if (!isExternalResource)
    {
        u8 *englishBuf = OpenEnglishFile(filepath);
        if (englishBuf)
        {
            Supervisor::DebugPrint("%s English override\n", filepath);
            return englishBuf;
        }
    }

    if (!isExternalResource)
    {
        filename = strrchr(filepath, '\\');
        if (!filename)
        {
            filename = filepath;
        }
        else
        {
            filename++;
        }

        filename = strrchr(filename, '/');
        if (!filename)
        {
            filename = filepath;
        }
        else
        {
            filename++;
        }
        fsize = g_Pbg4Archive.GetEntrySize(filename);
        g_LastFileSize = fsize;
        if (fsize == 0)
        {
            g_GameErrorContext.Fatal("error : %s is not found in arcfile.\n", filename);
            return NULL;
        }
        if (fsize != 0)
        {
            Supervisor::DebugPrint("%s Decode ... \n", filename);
            buf = (u8 *)malloc(fsize);
            if (!buf)
            {
                return NULL;
            }

            g_Pbg4Archive.ReadDecompressEntry(filename, buf);
            return buf;
        }
    }
    Supervisor::DebugPrint("%s Load ... \n", filepath);
    file = fopen(filepath, "rb");
    if (!file)
    {
        Supervisor::DebugPrint("error : %s is not found.\n", filepath);
        return NULL;
    }

    fseek(file, 0, SEEK_END);
    fsize = ftell(file);
    buf = (u8 *)malloc(fsize);
    if (!buf)
    {
        fclose(file);
        return NULL;
    }

    fseek(file, 0, SEEK_SET);
    if (fread(buf, 1, fsize, file) != fsize)
    {
        fclose(file);
        return NULL;
    }
    g_LastFileSize = fsize;
    fclose(file);
    return buf;
}

i32 FileSystem::CheckFileExists(const char *file)
{
    FILE *fp;

    fp = fopen(file, "rb");
    if (fp)
    {
        fclose(fp);
        return true;
    }
    return false;
}

i32 FileSystem::WriteDataToFile(const char *filename, const void *out, u32 bytesToWrite)
{
    FILE *file;
    u32 bytesWritten;

    file = fopen(filename, "wb");
    if (!file)
    {
        Supervisor::DebugPrint("error : %s write error\n", filename);
        return -1;
    }

    bytesWritten = fwrite(out, 1, bytesToWrite, file);
    if (bytesToWrite != bytesWritten)
    {
        fclose(file);
        Supervisor::DebugPrint("error : %s write error\n", filename);
        return -2;
    }
    fclose(file);
    Supervisor::DebugPrint("%s write ...\n", filename);
    return 0;
}
