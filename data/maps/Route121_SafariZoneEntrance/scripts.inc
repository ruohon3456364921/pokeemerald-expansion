Route121_SafariZoneEntrance_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Route121_SafariZoneEntrance_OnFrame
	.byte 0

Route121_SafariZoneEntrance_OnFrame:
	map_script_2 VAR_SAFARI_WARP_STATE, SAFARI_WARP_NO_STEPS, Route121_SafariZoneEntrance_EventScript_ExitSafariZone
	map_script_2 VAR_SAFARI_WARP_STATE, SAFARI_WARP_NO_BALLS, Route121_SafariZoneEntrance_EventScript_ExitSafariZone
	map_script_2 VAR_SAFARI_WARP_STATE, SAFARI_WARP_NO_BALLS_MID_BATTLE, Route121_SafariZoneEntrance_EventScript_ExitSafariZone
	map_script_2 VAR_SAFARI_WARP_STATE, SAFARI_WARP_RETIRING, Route121_SafariZoneEntrance_EventScript_ExitSafariZone
	map_script_2 VAR_SAFARI_WARP_STATE, SAFARI_WARP_WHITEOUT, Route121_SafariZoneEntrance_EventScript_ExitSafariZone
	.2byte 0

Route121_SafariZoneEntrance_EventScript_ExitSafariZone::
	lockall
	applymovement LOCALID_PLAYER, Route121_SafariZoneEntrance_Movement_ExitSafariZone
	waitmovement 0
	setvar VAR_SAFARI_WARP_STATE, 0
	releaseall
	end

Route121_SafariZoneEntrance_Movement_ExitSafariZone:
	walk_up
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

Route121_SafariZoneEntrance_EventScript_WelcomeAttendant::
	lock
	faceplayer
	goto_if_set FLAG_SAFARI_WELCOME_GIFT, Route121_SafariZoneEntrance_EventScript_WelcomeAttendantZones
	msgbox Route121_SafariZoneEntrance_Text_WelcomeToSafariZone, MSGBOX_DEFAULT
	closemessage
@ 赠予全部进化石与进化道具各 30 个
	additem ITEM_AUSPICIOUS_ARMOR, 30
	additem ITEM_BLACK_AUGURITE, 30
	additem ITEM_CHIPPED_POT, 30
	additem ITEM_CRACKED_POT, 30
	additem ITEM_DAWN_STONE, 30
	additem ITEM_DEEP_SEA_SCALE, 30
	additem ITEM_DEEP_SEA_TOOTH, 30
	additem ITEM_DRAGON_SCALE, 30
	additem ITEM_DUBIOUS_DISC, 30
	additem ITEM_DUSK_STONE, 30
	additem ITEM_ELECTIRIZER, 30
	additem ITEM_FIRE_STONE, 30
	additem ITEM_GALARICA_CUFF, 30
	additem ITEM_GALARICA_WREATH, 30
	additem ITEM_ICE_STONE, 30
	additem ITEM_KINGS_ROCK, 30
	additem ITEM_LEAF_STONE, 30
	additem ITEM_LINKING_CORD, 30
	additem ITEM_MAGMARIZER, 30
	additem ITEM_MALICIOUS_ARMOR, 30
	additem ITEM_MASTERPIECE_TEACUP, 30
	additem ITEM_METAL_ALLOY, 30
	additem ITEM_METAL_COAT, 30
	additem ITEM_MOON_STONE, 30
	additem ITEM_OVAL_STONE, 30
	additem ITEM_PEAT_BLOCK, 30
	additem ITEM_PRISM_SCALE, 30
	additem ITEM_PROTECTOR, 30
	additem ITEM_RAZOR_CLAW, 30
	additem ITEM_RAZOR_FANG, 30
	additem ITEM_REAPER_CLOTH, 30
	additem ITEM_SACHET, 30
	additem ITEM_SCROLL_OF_DARKNESS, 30
	additem ITEM_SCROLL_OF_WATERS, 30
	additem ITEM_SHINY_STONE, 30
	additem ITEM_SUN_STONE, 30
	additem ITEM_SWEET_APPLE, 30
	additem ITEM_SYRUPY_APPLE, 30
	additem ITEM_TART_APPLE, 30
	additem ITEM_THUNDER_STONE, 30
	additem ITEM_UNREMARKABLE_TEACUP, 30
	additem ITEM_UPGRADE, 30
	additem ITEM_WATER_STONE, 30
	additem ITEM_WHIPPED_DREAM, 30
	setflag FLAG_SAFARI_WELCOME_GIFT
	release
	end

Route121_SafariZoneEntrance_EventScript_WelcomeAttendantZones::
	msgbox Route121_SafariZoneEntrance_Text_SafariZoneZones, MSGBOX_DEFAULT
	release
	end

Route121_SafariZoneEntrance_EventScript_InfoAttendant::
	lock
	faceplayer
	msgbox Route121_SafariZoneEntrance_Text_BallSupply, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route121_SafariZoneEntrance_EventScript_BallSupplyDeclined
	special GiveSafariZoneSupplies
	goto_if_eq VAR_RESULT, 0, Route121_SafariZoneEntrance_EventScript_BallSupplyBagFull
	msgbox Route121_SafariZoneEntrance_Text_BallSupplyReceived, MSGBOX_DEFAULT
	release
	end

Route121_SafariZoneEntrance_EventScript_BallSupplyDeclined::
	msgbox Route121_SafariZoneEntrance_Text_PlayAnotherTime, MSGBOX_DEFAULT
	release
	end

Route121_SafariZoneEntrance_EventScript_BallSupplyBagFull::
	msgbox Route121_SafariZoneEntrance_Text_BallSupplyBagFull, MSGBOX_DEFAULT
	release
	end

Route121_SafariZoneEntrance_EventScript_EntranceCounterTrigger::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	call Route121_SafariZoneEntrance_EventScript_CheckHasRoomForPokemon
	applymovement LOCALID_PLAYER, Route121_SafariZoneEntrance_Movement_EnterSafariZone
	waitmovement 0
	setvar VAR_SAFARI_WARP_STATE, SAFARI_WARP_ENTERING
	clearflag FLAG_GOOD_LUCK_SAFARI_ZONE
	warp MAP_SAFARI_ZONE_SOUTH, 32, 33
	waitstate
	end

Route121_SafariZoneEntrance_EventScript_CheckHasRoomForPokemon::
	getpartysize
	goto_if_ne VAR_RESULT, PARTY_SIZE, Route121_SafariZoneEntrance_EventScript_HasRoomForPokemon
	specialvar VAR_RESULT, ScriptCheckFreePokemonStorageSpace
	goto_if_eq VAR_RESULT, 1, Route121_SafariZoneEntrance_EventScript_HasRoomForPokemon
	msgbox Route121_SafariZoneEntrance_Text_PCIsFull, MSGBOX_DEFAULT
	goto Route121_SafariZoneEntrance_EventScript_MovePlayerBackFromCounter
	end

Route121_SafariZoneEntrance_EventScript_HasRoomForPokemon::
	return

Route121_SafariZoneEntrance_EventScript_MovePlayerBackFromCounter::
	closemessage
	applymovement LOCALID_PLAYER, Route121_SafariZoneEntrance_Movement_BackAwayFromCounter
	waitmovement 0
	releaseall
	end

Route121_SafariZoneEntrance_Movement_BackAwayFromCounter:
	walk_right
	step_end

Route121_SafariZoneEntrance_Movement_EnterSafariZone:
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_down
	delay_16
	step_end

Route121_SafariZoneEntrance_EventScript_TrainerTipSign::
	msgbox Route121_SafariZoneEntrance_Text_TrainerTip, MSGBOX_SIGN
	end

