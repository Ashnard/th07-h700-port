#include "EnglishTranslation.hpp"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>

namespace
{
struct TranslationTables
{
    bool loaded = false;
    bool active = false;
    std::map<std::string, std::string> ui;
    std::map<int, std::string> spells;
};

TranslationTables &GetTables()
{
    static TranslationTables tables;
    if (tables.loaded)
    {
        return tables;
    }
    tables.loaded = true;

    FILE *uiFile = fopen("english/ui.dat", "rb");
    if (uiFile != nullptr)
    {
        tables.active = true;
        char line[2048];
        while (fgets(line, sizeof(line), uiFile) != nullptr)
        {
            size_t len = strlen(line);
            while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r'))
            {
                line[--len] = '\0';
            }
            if (len == 0 || line[0] == '#')
            {
                continue;
            }
            char *equals = strchr(line, '=');
            if (equals == nullptr)
            {
                continue;
            }
            *equals = '\0';
            tables.ui[line] = equals + 1;
        }
        fclose(uiFile);
    }

    FILE *spellFile = fopen("english/spells.dat", "rb");
    if (spellFile != nullptr)
    {
        char line[1024];
        while (fgets(line, sizeof(line), spellFile) != nullptr)
        {
            size_t len = strlen(line);
            while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r'))
            {
                line[--len] = '\0';
            }
            char *tab = strchr(line, '\t');
            if (tab == nullptr)
            {
                continue;
            }
            char *name = tab + 1;
            *tab = '\0';
            char *end = nullptr;
            long id = strtol(line, &end, 10);
            if (end != line)
            {
                tables.spells[(int)id] = name;
            }
        }
        fclose(spellFile);
    }

    return tables;
}
} // namespace

namespace EnglishTranslation
{
const char *Text(const char *key, const char *fallback)
{
    TranslationTables &tables = GetTables();
    if (key != nullptr)
    {
        auto it = tables.ui.find(key);
        if (it != tables.ui.end())
        {
            return it->second.c_str();
        }
    }
    return fallback;
}

const char *Indexed(const char *prefix, int index, const char *fallback)
{
    TranslationTables &tables = GetTables();
    if (prefix != nullptr)
    {
        std::string key = std::string(prefix) + std::to_string(index);
        auto it = tables.ui.find(key);
        if (it != tables.ui.end())
        {
            return it->second.c_str();
        }
    }
    return fallback;
}

const char *SpellName(int id, const char *fallback)
{
    TranslationTables &tables = GetTables();
    auto it = tables.spells.find(id);
    if (it != tables.spells.end())
    {
        return it->second.c_str();
    }
    return fallback;
}

const char *Character(int id, const char *fallback)
{
    return Indexed("char.", id, fallback);
}

bool IsActive()
{
    return GetTables().active;
}
} // namespace EnglishTranslation
