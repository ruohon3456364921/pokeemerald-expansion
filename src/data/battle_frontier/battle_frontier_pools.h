#ifndef GUARD_BATTLE_FRONTIER_POOLS_H
#define GUARD_BATTLE_FRONTIER_POOLS_H

// Battle Frontier archetype pools.
//
// Every trainer references FRONTIER_POOL_REFS (6) pool ids in
// struct BattleFrontierTrainer.poolIds[]. When a facility needs a party of
// N mons, N pools are picked from those 6 references (a reference may
// repeat); one mon is drawn from each picked pool, and the party never
// repeats a species, a held item or an exact mon id.
//
// Pools 0-2 keep working content so the game stays playable while you
// redesign everything else. Pools 3-31 are empty: fill them with
// FRONTIER_MON_* ids. Every pool must end with POOL_EMPTY.

#include "constants/battle_frontier_mons.h"
#include "battle_frontier.h"
#include "battle_frontier_trainer_mons.h"

#define FRONTIER_POOL_COUNT 32
#define POOL_EMPTY 0xFFFF

// Retries for one party slot before falling back to any non-empty pool.
#define FRONTIER_POOL_CHOOSE_RETRIES 32
#define FRONTIER_POOL_FALLBACK_RETRIES 64

// ---- Example pools (kept for testing) -------------------------------
static const u16 sFrontierPool_00[] = { FRONTIER_MONS_YOUNGSTER_LASS_1 };
static const u16 sFrontierPool_01[] = { FRONTIER_MONS_GENERAL_A };
static const u16 sFrontierPool_02[] = { FRONTIER_MONS_EEVEELUTIONS };

// ---- Empty pools, fill these with your own archetypes ----------------
static const u16 sFrontierPool_03[] = { POOL_EMPTY };
static const u16 sFrontierPool_04[] = { POOL_EMPTY };
static const u16 sFrontierPool_05[] = { POOL_EMPTY };
static const u16 sFrontierPool_06[] = { POOL_EMPTY };
static const u16 sFrontierPool_07[] = { POOL_EMPTY };
static const u16 sFrontierPool_08[] = { POOL_EMPTY };
static const u16 sFrontierPool_09[] = { POOL_EMPTY };
static const u16 sFrontierPool_10[] = { POOL_EMPTY };
static const u16 sFrontierPool_11[] = { POOL_EMPTY };
static const u16 sFrontierPool_12[] = { POOL_EMPTY };
static const u16 sFrontierPool_13[] = { POOL_EMPTY };
static const u16 sFrontierPool_14[] = { POOL_EMPTY };
static const u16 sFrontierPool_15[] = { POOL_EMPTY };
static const u16 sFrontierPool_16[] = { POOL_EMPTY };
static const u16 sFrontierPool_17[] = { POOL_EMPTY };
static const u16 sFrontierPool_18[] = { POOL_EMPTY };
static const u16 sFrontierPool_19[] = { POOL_EMPTY };
static const u16 sFrontierPool_20[] = { POOL_EMPTY };
static const u16 sFrontierPool_21[] = { POOL_EMPTY };
static const u16 sFrontierPool_22[] = { POOL_EMPTY };
static const u16 sFrontierPool_23[] = { POOL_EMPTY };
static const u16 sFrontierPool_24[] = { POOL_EMPTY };
static const u16 sFrontierPool_25[] = { POOL_EMPTY };
static const u16 sFrontierPool_26[] = { POOL_EMPTY };
static const u16 sFrontierPool_27[] = { POOL_EMPTY };
static const u16 sFrontierPool_28[] = { POOL_EMPTY };
static const u16 sFrontierPool_29[] = { POOL_EMPTY };
static const u16 sFrontierPool_30[] = { POOL_EMPTY };
static const u16 sFrontierPool_31[] = { POOL_EMPTY };

static const u16 *const sFrontierPools[FRONTIER_POOL_COUNT] =
{
    sFrontierPool_00, sFrontierPool_01, sFrontierPool_02, sFrontierPool_03,
    sFrontierPool_04, sFrontierPool_05, sFrontierPool_06, sFrontierPool_07,
    sFrontierPool_08, sFrontierPool_09, sFrontierPool_10, sFrontierPool_11,
    sFrontierPool_12, sFrontierPool_13, sFrontierPool_14, sFrontierPool_15,
    sFrontierPool_16, sFrontierPool_17, sFrontierPool_18, sFrontierPool_19,
    sFrontierPool_20, sFrontierPool_21, sFrontierPool_22, sFrontierPool_23,
    sFrontierPool_24, sFrontierPool_25, sFrontierPool_26, sFrontierPool_27,
    sFrontierPool_28, sFrontierPool_29, sFrontierPool_30, sFrontierPool_31,
};

#endif // GUARD_BATTLE_FRONTIER_POOLS_H
