#ifndef GUARD_SAFARI_ZONE_WILD_H
#define GUARD_SAFARI_ZONE_WILD_H

#include "constants/species.h"

// 狩猎地带六区野生宝可梦规则（改版）。
// 一区：一般/幽灵/格斗   二区：草/虫/飞行   三区：超能/妖精/恶
// 四区：岩石/地面/钢     五区：水/冰/龙       六区：火/毒/电
#define SAFARI_ZONE_WILD_LEVEL      100   // 出现等级
#define SAFARI_ZONE_WEIGHT_DEFAULT  10    // 图鉴未登录时的权重
#define SAFARI_ZONE_WEIGHT_CAUGHT   3     // 图鉴已捕获（已登录）时的权重

// 返回当前地图所属的狩猎地带区域（1~6）；不在六区内返回 0。
u8 GetSafariZoneNumber(void);

// 按区域规则抽取一只宝可梦（不创建）；无可用候选时返回 SPECIES_NONE。
enum Species SafariZone_PickWildSpecies(void);

// 按区域规则抽取并创建一只 100 级宝可梦；成功返回 TRUE。
bool8 SafariZone_TryGenerateWildMon(void);

#endif // GUARD_SAFARI_ZONE_WILD_H
