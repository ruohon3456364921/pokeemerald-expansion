BattleFrontier_Lounge4_MapScripts::
	.byte 0

BattleFrontier_Lounge4_EventScript_EggMoveTutor::
	lock
	faceplayer
	msgbox BattleFrontier_Lounge4_Text_EggMoveTutorIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BattleFrontier_Lounge4_EventScript_MoveTutorComeAgain
	setmoverelearnerstate MOVE_RELEARNER_EGG_MOVES
	goto BattleFrontier_Lounge4_EventScript_MoveTutorChooseMon
	end

BattleFrontier_Lounge4_EventScript_LevelUpMoveTutor::
	lock
	faceplayer
	msgbox BattleFrontier_Lounge4_Text_LevelUpMoveTutorIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BattleFrontier_Lounge4_EventScript_MoveTutorComeAgain
	setmoverelearnerstate MOVE_RELEARNER_LEVEL_UP_MOVES
	goto BattleFrontier_Lounge4_EventScript_MoveTutorChooseMon
	end

BattleFrontier_Lounge4_EventScript_TutorMoveTutor::
	lock
	faceplayer
	msgbox BattleFrontier_Lounge4_Text_TutorMoveTutorIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BattleFrontier_Lounge4_EventScript_MoveTutorComeAgain
	setmoverelearnerstate MOVE_RELEARNER_TUTOR_MOVES
	goto BattleFrontier_Lounge4_EventScript_MoveTutorChooseMon
	end

BattleFrontier_Lounge4_EventScript_MoveTutorChooseMon::
	msgbox BattleFrontier_Lounge4_Text_MoveTutorWhichMon, MSGBOX_DEFAULT
	chooseboxmon SELECT_PC_MON_MOVE_RELEARNER
	waitstate
	goto_if_eq VAR_0x8004, PARTY_NOTHING_CHOSEN, BattleFrontier_Lounge4_EventScript_MoveTutorComeAgain
	special IsSelectedMonEgg
	goto_if_eq VAR_RESULT, TRUE, BattleFrontier_Lounge4_EventScript_MoveTutorCantTeachEgg
	special Special_HasMoveToRelearn
	goto_if_eq VAR_RESULT, FALSE, BattleFrontier_Lounge4_EventScript_MoveTutorNoMove
	msgbox BattleFrontier_Lounge4_Text_MoveTutorTeachWhich, MSGBOX_DEFAULT
	special TeachMoveRelearnerMove
	goto_if_eq VAR_RESULT, FALSE, BattleFrontier_Lounge4_EventScript_MoveTutorComeAgain
	msgbox BattleFrontier_Lounge4_Text_MoveTutorDone, MSGBOX_DEFAULT
	release
	end

BattleFrontier_Lounge4_EventScript_MoveTutorNoMove::
	msgbox BattleFrontier_Lounge4_Text_MoveTutorNoMove, MSGBOX_DEFAULT
	release
	end

BattleFrontier_Lounge4_EventScript_MoveTutorCantTeachEgg::
	msgbox BattleFrontier_Lounge4_Text_MoveTutorCantTeachEgg, MSGBOX_DEFAULT
	release
	end

BattleFrontier_Lounge4_EventScript_MoveTutorComeAgain::
	msgbox BattleFrontier_Lounge4_Text_MoveTutorComeAgain, MSGBOX_DEFAULT
	release
	end

BattleFrontier_Lounge4_Text_EggMoveTutorIntro:
    .string "我是研究蛋招式的专家。\p宝可梦从蛋里继承的招式，\n我全都知道。\p要让我教你的宝可梦\n蛋招式吗？$"

BattleFrontier_Lounge4_Text_LevelUpMoveTutorIntro:
    .string "我研究的是宝可梦\n成长过程中学会的招式。\p要让你的宝可梦\n学会升级招式吗？$"

BattleFrontier_Lounge4_Text_TutorMoveTutorIntro:
    .string "我这里收录了各种\n可以教给宝可梦的招式。\p要让我教你的宝可梦\n教学招式吗？$"

BattleFrontier_Lounge4_Text_MoveTutorWhichMon:
    .string "要教哪只宝可梦？$"

BattleFrontier_Lounge4_Text_MoveTutorTeachWhich:
    .string "要学哪个招式？$"

BattleFrontier_Lounge4_Text_MoveTutorDone:
    .string "招式教学完成了！$"

BattleFrontier_Lounge4_Text_MoveTutorNoMove:
    .string "抱歉……\p我没有能教给\n这只宝可梦的招式。$"

BattleFrontier_Lounge4_Text_MoveTutorCantTeachEgg:
    .string "嗯……\p蛋应该没法学习招式吧？$"

BattleFrontier_Lounge4_Text_MoveTutorComeAgain:
    .string "想学招式的时候，\n再来找我吧。$"
