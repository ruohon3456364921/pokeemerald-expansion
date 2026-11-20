#include "global.h"
#include "item.h"
#include "pokedex.h"
#include "pokemon.h"
#include "random.h"
#include "safari_zone_wild.h"
#include "wild_encounter.h"

// 六区对应属性：一区一般/幽灵/格斗，二区草/虫/飞行，三区超能/妖精/恶，
// 四区岩石/地面/钢，五区水/冰/龙，六区火/毒/电。
static const enum Type sSafariZoneTypes[6][3] =
{
    { TYPE_NORMAL,  TYPE_GHOST,  TYPE_FIGHTING },
    { TYPE_GRASS,   TYPE_BUG,    TYPE_FLYING   },
    { TYPE_PSYCHIC, TYPE_FAIRY,  TYPE_DARK     },
    { TYPE_ROCK,    TYPE_GROUND, TYPE_STEEL    },
    { TYPE_WATER,   TYPE_ICE,    TYPE_DRAGON   },
    { TYPE_FIRE,    TYPE_POISON, TYPE_ELECTRIC },
};

#define SAFARI_BITSET_SIZE ((NUM_SPECIES + 7) / 8)

// 是否有前置进化（即不是初始阶段）。启动时一次性计算。
EWRAM_DATA static u8 sSafariPreEvoBits[SAFARI_BITSET_SIZE] = {0};
// 最终可出现的物种（初始阶段 + 非神兽/幻兽/异兽/悖谬 + 非特殊形态）。
EWRAM_DATA static u8 sSafariEligibleBits[SAFARI_BITSET_SIZE] = {0};
EWRAM_DATA static bool8 sSafariPoolReady = FALSE;

u8 GetSafariZoneNumber(void)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;

    switch (map)
    {
    case MAP_SAFARI_ZONE_SOUTH:     return 1;
    case MAP_SAFARI_ZONE_SOUTHWEST: return 2;
    case MAP_SAFARI_ZONE_NORTHWEST: return 3;
    case MAP_SAFARI_ZONE_NORTH:     return 4;
    case MAP_SAFARI_ZONE_SOUTHEAST: return 5;
    case MAP_SAFARI_ZONE_NORTHEAST: return 6;
    default:                        return 0;
    }
}

// 带帽皮卡丘、换装皮卡丘、搭档皮卡丘、超级巨皮卡丘等特殊形态不出现。
// 普通皮卡丘因为有皮丘这个前置进化，会被“初始阶段”规则自然排除。
static bool8 IsSpecialPikachu(enum Species species)
{
    switch (species)
    {
    case SPECIES_PIKACHU_COSPLAY:
    case SPECIES_PIKACHU_ROCK_STAR:
    case SPECIES_PIKACHU_BELLE:
    case SPECIES_PIKACHU_POP_STAR:
    case SPECIES_PIKACHU_PHD:
    case SPECIES_PIKACHU_LIBRE:
    case SPECIES_PIKACHU_ORIGINAL:
    case SPECIES_PIKACHU_HOENN:
    case SPECIES_PIKACHU_SINNOH:
    case SPECIES_PIKACHU_UNOVA:
    case SPECIES_PIKACHU_KALOS:
    case SPECIES_PIKACHU_ALOLA:
    case SPECIES_PIKACHU_PARTNER:
    case SPECIES_PIKACHU_WORLD:
    case SPECIES_PIKACHU_STARTER:
    case SPECIES_PIKACHU_GMAX:
        return TRUE;
    default:
        return FALSE;
    }
}

static void BuildSafariPool(void)
{
    u32 i, j;

    memset(sSafariPreEvoBits, 0, sizeof(sSafariPreEvoBits));
    memset(sSafariEligibleBits, 0, sizeof(sSafariEligibleBits));

    // 第一遍：标记所有“被其他物种进化而来”的目标，即非初始阶段。
    for (i = 1; i < NUM_SPECIES; i++)
    {
        const struct Evolution *evolutions;

        if (!IsSpeciesEnabled((enum Species)i))
            continue;

        evolutions = gSpeciesInfo[i].evolutions;
        if (evolutions == NULL)
            continue;

        for (j = 0; evolutions[j].method != EVOLUTIONS_END; j++)
        {
            enum Species target = SanitizeSpeciesId(evolutions[j].targetSpecies);

            if (target > SPECIES_NONE && target < NUM_SPECIES)
                sSafariPreEvoBits[target >> 3] |= 1 << (target & 7);
        }
    }

    // 第二遍：筛选初始阶段且非神兽/幻兽/究极异兽/悖谬种/特殊形态的物种。
    for (i = 1; i < NUM_SPECIES; i++)
    {
        const struct SpeciesInfo *info;

        if (!IsSpeciesEnabled((enum Species)i))
            continue;

        info = &gSpeciesInfo[i];

        // 有前置进化 → 不是初始阶段。
        if (sSafariPreEvoBits[i >> 3] & (1 << (i & 7)))
            continue;

        // 没有全国图鉴编号的占位物种。
        if (info->natDexNum == NATIONAL_DEX_NONE)
            continue;

        if (info->isRestrictedLegendary || info->isSubLegendary
         || info->isMythical || info->isUltraBeast || info->isParadox
         || info->isTotem || info->isMegaEvolution
         || info->isPrimalReversion || info->isUltraBurst
         || info->isGigantamax || info->isTeraForm)
            continue;

        if (IsSpecialPikachu((enum Species)i))
            continue;

        sSafariEligibleBits[i >> 3] |= 1 << (i & 7);
    }

    sSafariPoolReady = TRUE;
}

static u32 GetSafariWeight(enum Species species)
{
    enum NationalDexOrder dexNum = gSpeciesInfo[species].natDexNum;

    if (dexNum != NATIONAL_DEX_NONE && GetSetPokedexFlag(dexNum, FLAG_GET_CAUGHT))
        return SAFARI_ZONE_WEIGHT_CAUGHT;

    return SAFARI_ZONE_WEIGHT_DEFAULT;
}

static bool8 TypeInZone(enum Type type, u8 zone)
{
    u8 i;

    for (i = 0; i < 3; i++)
    {
        if (sSafariZoneTypes[zone - 1][i] == type)
            return TRUE;
    }

    return FALSE;
}

static bool8 SpeciesMatchesZone(enum Species species, u8 zone)
{
    const struct SpeciesInfo *info = &gSpeciesInfo[species];

    return TypeInZone(info->types[0], zone) || TypeInZone(info->types[1], zone);
}

enum Species SafariZone_PickWildSpecies(void)
{
    u8 zone = GetSafariZoneNumber();
    u32 i, total = 0, roll;

    if (zone == 0)
        return SPECIES_NONE;

    if (!sSafariPoolReady)
        BuildSafariPool();

    // 先求本区总权重。
    for (i = 1; i < NUM_SPECIES; i++)
    {
        if (!(sSafariEligibleBits[i >> 3] & (1 << (i & 7))))
            continue;
        if (!SpeciesMatchesZone((enum Species)i, zone))
            continue;

        total += GetSafariWeight((enum Species)i);
    }

    if (total == 0)
        return SPECIES_NONE;

    roll = Random() % total;

    // 按权重抽取。
    for (i = 1; i < NUM_SPECIES; i++)
    {
        u32 weight;

        if (!(sSafariEligibleBits[i >> 3] & (1 << (i & 7))))
            continue;
        if (!SpeciesMatchesZone((enum Species)i, zone))
            continue;

        weight = GetSafariWeight((enum Species)i);
        if (roll < weight)
            return (enum Species)i;

        roll -= weight;
    }

    return SPECIES_NONE;
}

bool8 SafariZone_TryGenerateWildMon(void)
{
    enum Species species = SafariZone_PickWildSpecies();

    if (species == SPECIES_NONE)
        return FALSE;

    CreateWildMon(species, SAFARI_ZONE_WILD_LEVEL);
    return TRUE;
}
