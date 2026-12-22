;;;=========================================================================;;;
;;; Copyright 2022 Matthew D. Steele <mdsteele@alum.mit.edu>                ;;;
;;;                                                                         ;;;
;;; This file is part of Annalog.                                           ;;;
;;;                                                                         ;;;
;;; Annalog is free software: you can redistribute it and/or modify it      ;;;
;;; under the terms of the GNU General Public License as published by the   ;;;
;;; Free Software Foundation, either version 3 of the License, or (at your  ;;;
;;; option) any later version.                                              ;;;
;;;                                                                         ;;;
;;; Annalog is distributed in the hope that it will be useful, but WITHOUT  ;;;
;;; ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or   ;;;
;;; FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License   ;;;
;;; for more details.                                                       ;;;
;;;                                                                         ;;;
;;; You should have received a copy of the GNU General Public License along ;;;
;;; with Annalog.  If not, see <http://www.gnu.org/licenses/>.              ;;;
;;;=========================================================================;;;

.INCLUDE "../charmap.inc"
.INCLUDE "../cpu.inc"
.INCLUDE "../flag.inc"
.INCLUDE "../machine.inc"
.INCLUDE "../macros.inc"
.INCLUDE "../menu.inc"
.INCLUDE "../program.inc"

.IMPORT DataA_Console_ActName_u8_arr
.IMPORT DataA_Console_BeepName_u8_arr
.IMPORT DataA_Console_EndName_u8_arr
.IMPORT DataA_Console_GotoName_u8_arr
.IMPORT DataA_Console_RetName_u8_arr
.IMPORT DataA_Console_IfName_u8_arr
.IMPORT DataA_Console_MoveName_u8_arr
.IMPORT DataA_Console_RestName_u8_arr
.IMPORT DataA_Console_SkipName_u8_arr
.IMPORT DataA_Console_SyncName_u8_arr
.IMPORT DataA_Console_TilName_u8_arr
.IMPORT FuncA_Console_IsRetInstruction
.IMPORT Ram_MenuCols_u8_arr
.IMPORT Ram_MenuRows_u8_arr
.IMPORT Ram_ProgressFlags_arr
.IMPORTZP Zp_ConsoleNumInstRows_u8
.IMPORTZP Zp_Current_sMachine_ptr
.IMPORTZP Zp_Current_sMenu_ptr
.IMPORTZP Zp_EasyRules_u8
.IMPORTZP Zp_LangCode_u8
.IMPORTZP Zp_LangWhole_u8
.IMPORTZP Zp_MenuItem_u8
.IMPORTZP Zp_MenuNominalCol_u8

;;;=========================================================================;;;

;;; The menu tile column numbers for the left and right columns of the opcode
;;; menu.
kOpcodeMenuLeftCol  = 0
kOpcodeMenuRightCol = 5
;;; (Easy version) The column for the RET item when it's to the right of
;;; "delete" and has its Japanese name, which is four tiles wide.
kOpcodeMenuWideRetCol = 4

;;;=========================================================================;;;

.SEGMENT "PRGA_Console"

;;; +--------+
;;; |BEEP END|
;;; |REST MUL|
;;; |SYNC SUB|
;;; |COPY ADD|
;;; |SKIP TIL|
;;; |GOTO IF |
;;; |MOVE ACT|
;;; |delete  |
;;; +--------+
.PROC DataA_Console_Opcode_sMenu
    D_STRUCT sMenu
    d_byte Type_eField, eField::Opcode
    d_byte WidthsMinusOne_u8_arr
    .byte 1, 2, 3, 1, 1, 2, 2, 3, 1, 2, 2, 3, 2, 2, 2, 3  ; (Japanese version)
    d_addr Labels_u8_arr_ptr_arr
    D_ARRAY .enum, eOpcode, kSizeofAddr
    d_addr Empty, _LabelEmpty
    d_addr Copy,  _LabelCopy
    d_addr Sync,  DataA_Console_SyncName_u8_arr
    d_addr Add,   _LabelAdd
    d_addr Sub,   _LabelSub
    d_addr Mul,   _LabelMul
    d_addr Goto,  DataA_Console_GotoName_u8_arr
    d_addr Skip,  DataA_Console_SkipName_u8_arr
    d_addr If,    DataA_Console_IfName_u8_arr
    d_addr Til,   DataA_Console_TilName_u8_arr
    d_addr Act,   DataA_Console_ActName_u8_arr
    d_addr Move,  DataA_Console_MoveName_u8_arr
    d_addr Rest,  DataA_Console_RestName_u8_arr
    d_addr Beep,  DataA_Console_BeepName_u8_arr
    d_addr End,   DataA_Console_EndName_u8_arr
    d_addr Nop,   DataA_Console_RetName_u8_arr
    D_END
    d_addr OnUp_func_ptr,    _OnUp
    d_addr OnDown_func_ptr,  _OnDown
    d_addr OnLeft_func_ptr,  _OnLeft
    d_addr OnRight_func_ptr, _OnRight
    D_END
_LabelEmpty: .byte $88, $8c  ; (Japanese version) "DELETE"
_LabelCopy:  .byte $82, $91, $8c  ; (Japanese version) "COPY"
_LabelAdd:   .byte $8f, $8c  ; (Japanese version) "ADD"
_LabelSub:   .byte $9a, $87  ; (Japanese version) "SUB"
_LabelMul:   .byte $85, $88, $a8  ; (Japanese version) "MUL"
_OnRight:
    ldx Zp_MenuItem_u8
    lda Ram_MenuRows_u8_arr, x
    sta T0  ; current menu row
    ;; Check all menu items, and find the item that is in the same row as the
    ;; current item, but in the right column.
    ldx #kMaxMenuItems - 1
    @loop:
    lda Ram_MenuCols_u8_arr, x
    .assert kOpcodeMenuLeftCol = 0, error
    beq @continue
    lda Ram_MenuRows_u8_arr, x
    cmp T0  ; current menu row
    bne @continue
    stx Zp_MenuItem_u8
    rts
    @continue:
    dex
    bpl @loop
    ;; If no such item exists, then try moving to the lowest item in the
    ;; right-hand column.
    lda #kOpcodeMenuRightCol  ; param: menu col
    bne _UpFromCol  ; unconditional
_OnUp:
    lda Zp_MenuNominalCol_u8  ; param: menu col
    .assert kOpcodeMenuLeftCol = 0, error
    beq _UpFromCol
    lda #kOpcodeMenuRightCol  ; (Easy version) RET may be in its own column
    fall _UpFromCol
_UpFromCol:
    sta T1  ; current menu col
    ldx Zp_MenuItem_u8
    lda Ram_MenuRows_u8_arr, x
    beq @wrapAroundToBottom
    sta T0  ; current menu row
    lda #0
    sta T2  ; best new row so far
    lda #$ff
    sta T3  ; best new item so far
    ;; Check all menu items, and find the lowest possible one that is still
    ;; above the current item and in the same column.
    ldx #kMaxMenuItems - 1
    @loop:
    lda Ram_MenuCols_u8_arr, x
    cmp T1  ; current menu col
    bne @continue
    lda Ram_MenuRows_u8_arr, x
    cmp T0  ; current menu row
    bge @continue
    cmp T2  ; best new row so far
    blt @continue
    sta T2  ; best new row so far
    stx T3  ; best new item so far
    @continue:
    dex
    bpl @loop
    ;; If we found any such item, set it as the new selected item.
    lda T3  ; best new item so far
    bmi @doNotSet
    sta Zp_MenuItem_u8
    @doNotSet:
    rts
    @wrapAroundToBottom:
    sta T3  ; new item (eOpcode::Empty)
    beq _SetItemToT3OrRet  ; unconditional
;;; (Easy version) Sets the menu item to T3, unless that's the "delete" item and
;;; we're in the right column and the RET item is present, in which case this
;;; picks the RET item instead.
_SetItemToT3OrRet:
    ldx T3  ; new item
    bne @setItem
    lda T1  ; current menu col
    .assert kOpcodeMenuLeftCol = 0, error
    beq @setItem
    lda Ram_MenuRows_u8_arr + eOpcode::Nop
    bmi @setItem
    lda Ram_MenuCols_u8_arr + eOpcode::Nop
    .assert kOpcodeMenuLeftCol = 0, error
    beq @setItem
    ldx #eOpcode::Nop
    @setItem:
    stx Zp_MenuItem_u8
    rts
_OnDown:
    ldx Zp_MenuItem_u8
    .assert eOpcode::Empty = 0, error
    beq _WrapAroundToTop
    lda Ram_MenuRows_u8_arr, x
    sta T0  ; current menu row
    lda Ram_MenuCols_u8_arr, x
    sta T1  ; current menu col
    .assert kOpcodeMenuLeftCol = 0, error
    beq @notRet
    cpx #eOpcode::Nop
    beq _WrapAroundToTop  ; (Easy version) RET is on the bottom row
    @notRet:
    ;; If we don't find anything else, default to the "delete" option at the
    ;; bottom.
    ldy Zp_ConsoleNumInstRows_u8
    dey
    sty T2  ; best new row so far
    lda #eOpcode::Empty
    sta T3  ; best new item so far
    ;; Check all menu items, and find the highest possible one that is still
    ;; below the current item and in the same column.
    ldx #kMaxMenuItems - 1
    @loop:
    lda Ram_MenuCols_u8_arr, x
    cmp T1  ; current menu col
    bne @continue
    lda Ram_MenuRows_u8_arr, x
    cmp T0  ; current menu row
    ble @continue
    cmp T2  ; best new row so far
    bge @continue
    sta T2  ; best new row so far
    stx T3  ; best new item so far
    @continue:
    dex
    bpl @loop
    ;; Set whatever we found as the new selected item.
    jmp _SetItemToT3OrRet
_WrapAroundToTop:
    lda Zp_MenuNominalCol_u8
    .assert kOpcodeMenuLeftCol = 0, error
    beq @setCol
    lda #kOpcodeMenuRightCol  ; (Easy version) RET may be in its own column
    @setCol:
    sta T1  ; nominal menu col
    lda #eOpcode::Empty
    sta T3  ; best new item so far
    ;; Check all menu items, and pick one in the top row (there are at most two
    ;; such items).  If possible, prefer the one with whose column matches
    ;; Zp_MenuNominalCol_u8.
    ldx #kMaxMenuItems - 1
    @loop:
    lda Ram_MenuRows_u8_arr, x
    bne @continue  ; not in top row
    lda Ram_MenuCols_u8_arr, x
    cmp T1  ; nominal menu col
    beq @isBest
    stx T3  ; best new item so far
    @continue:
    dex
    bpl @loop
    ;; Set whatever we found as the new selected item.
    ldx T3  ; best new item so far
    @isBest:
    stx Zp_MenuItem_u8
    rts
_OnLeft:
    ldx Zp_MenuItem_u8
    lda Ram_MenuRows_u8_arr, x
    sta T0  ; current menu row
    ;; Check all menu items, and find the item that is in the same row as the
    ;; current item, but in the left column.
    ldx #kMaxMenuItems - 1
    @loop:
    lda Ram_MenuCols_u8_arr, x
    .assert kOpcodeMenuLeftCol = 0, error
    bne @continue
    lda Ram_MenuRows_u8_arr, x
    cmp T0  ; current menu row
    beq @setItem
    @continue:
    dex
    bpl @loop
    ;; If no such item exists, then move to the "delete" menu item.
    ldx #eOpcode::Empty
    @setItem:
    stx Zp_MenuItem_u8
    rts
.ENDPROC

;;; (Settings version) The original English menu.
.PROC DataA_Console_OpcodeEn_sMenu
    D_STRUCT sMenu
    d_byte Type_eField, eField::Opcode
    d_byte WidthsMinusOne_u8_arr
    .byte 2, 3, 3, 2, 2, 2, 3, 3, 1, 2, 2, 3, 3, 3, 2, 2
    d_addr Labels_u8_arr_ptr_arr
    D_ARRAY .enum, eOpcode, kSizeofAddr
    d_addr Empty, _LabelEmpty
    d_addr Copy,  _LabelCopy
    d_addr Sync,  DataA_Console_SyncName_u8_arr + 5
    d_addr Add,   _LabelAdd
    d_addr Sub,   _LabelSub
    d_addr Mul,   _LabelMul
    d_addr Goto,  DataA_Console_GotoName_u8_arr + 5
    d_addr Skip,  DataA_Console_SkipName_u8_arr + 5
    d_addr If,    DataA_Console_IfName_u8_arr + 3
    d_addr Til,   DataA_Console_TilName_u8_arr + 3
    d_addr Act,   DataA_Console_ActName_u8_arr + 3
    d_addr Move,  DataA_Console_MoveName_u8_arr + 5
    d_addr Rest,  DataA_Console_RestName_u8_arr + 5
    d_addr Beep,  DataA_Console_BeepName_u8_arr + 5
    d_addr End,   DataA_Console_EndName_u8_arr + 3
    d_addr Nop,   DataA_Console_RetName_u8_arr + 5
    D_END
    d_addr OnUp_func_ptr,    DataA_Console_Opcode_sMenu::_OnUp
    d_addr OnDown_func_ptr,  DataA_Console_Opcode_sMenu::_OnDown
    d_addr OnLeft_func_ptr,  DataA_Console_Opcode_sMenu::_OnLeft
    d_addr OnRight_func_ptr, DataA_Console_Opcode_sMenu::_OnRight
    D_END
_LabelEmpty: .byte "del"  ; (Easy version) shortened so that RET fits
_LabelCopy:  .byte "COPY"
_LabelAdd:   .byte "ADD"
_LabelSub:   .byte "SUB"
_LabelMul:   .byte "MUL"
.ENDPROC

;;; (Settings version) The Japanese menu with the original names.
.PROC DataA_Console_OpcodeJx_sMenu
    D_STRUCT sMenu
    d_byte Type_eField, eField::Opcode
    d_byte WidthsMinusOne_u8_arr
    .byte 1, 3, 3, 2, 2, 2, 3, 3, 1, 2, 2, 3, 3, 3, 2, 2
    d_addr Labels_u8_arr_ptr_arr
    D_ARRAY .enum, eOpcode, kSizeofAddr
    d_addr Empty, _LabelEmpty
    d_addr Copy,  DataA_Console_OpcodeEn_sMenu::_LabelCopy
    d_addr Sync,  DataA_Console_SyncName_u8_arr + 5
    d_addr Add,   DataA_Console_OpcodeEn_sMenu::_LabelAdd
    d_addr Sub,   DataA_Console_OpcodeEn_sMenu::_LabelSub
    d_addr Mul,   DataA_Console_OpcodeEn_sMenu::_LabelMul
    d_addr Goto,  DataA_Console_GotoName_u8_arr + 5
    d_addr Skip,  DataA_Console_SkipName_u8_arr + 5
    d_addr If,    DataA_Console_IfName_u8_arr + 3
    d_addr Til,   DataA_Console_TilName_u8_arr + 3
    d_addr Act,   DataA_Console_ActName_u8_arr + 3
    d_addr Move,  DataA_Console_MoveName_u8_arr + 5
    d_addr Rest,  DataA_Console_RestName_u8_arr + 5
    d_addr Beep,  DataA_Console_BeepName_u8_arr + 5
    d_addr End,   DataA_Console_EndName_u8_arr + 3
    d_addr Nop,   DataA_Console_RetName_u8_arr + 5
    D_END
    d_addr OnUp_func_ptr,    DataA_Console_Opcode_sMenu::_OnUp
    d_addr OnDown_func_ptr,  DataA_Console_Opcode_sMenu::_OnDown
    d_addr OnLeft_func_ptr,  DataA_Console_Opcode_sMenu::_OnLeft
    d_addr OnRight_func_ptr, DataA_Console_Opcode_sMenu::_OnRight
    D_END
_LabelEmpty: .byte $88, $8c  ; "けす"
.ENDPROC

;;; (Settings version) The original English menu with Japanese names.
.PROC DataA_Console_OpcodeEj_sMenu
    D_STRUCT sMenu
    d_byte Type_eField, eField::Opcode
    d_byte WidthsMinusOne_u8_arr
    .byte 2, 2, 3, 1, 1, 2, 2, 3, 1, 2, 2, 3, 2, 2, 2, 3
    d_addr Labels_u8_arr_ptr_arr
    D_ARRAY .enum, eOpcode, kSizeofAddr
    d_addr Empty, DataA_Console_OpcodeEn_sMenu::_LabelEmpty
    d_addr Copy,  DataA_Console_Opcode_sMenu::_LabelCopy
    d_addr Sync,  DataA_Console_SyncName_u8_arr
    d_addr Add,   DataA_Console_Opcode_sMenu::_LabelAdd
    d_addr Sub,   DataA_Console_Opcode_sMenu::_LabelSub
    d_addr Mul,   DataA_Console_Opcode_sMenu::_LabelMul
    d_addr Goto,  DataA_Console_GotoName_u8_arr
    d_addr Skip,  DataA_Console_SkipName_u8_arr
    d_addr If,    DataA_Console_IfName_u8_arr
    d_addr Til,   DataA_Console_TilName_u8_arr
    d_addr Act,   DataA_Console_ActName_u8_arr
    d_addr Move,  DataA_Console_MoveName_u8_arr
    d_addr Rest,  DataA_Console_RestName_u8_arr
    d_addr Beep,  DataA_Console_BeepName_u8_arr
    d_addr End,   DataA_Console_EndName_u8_arr
    d_addr Nop,   DataA_Console_RetName_u8_arr
    D_END
    d_addr OnUp_func_ptr,   DataA_Console_Opcode_sMenu::_OnUp
    d_addr OnDown_func_ptr, DataA_Console_Opcode_sMenu::_OnDown
    d_addr OnLeft_func_ptr, DataA_Console_Opcode_sMenu::_OnLeft
    d_addr OnRight_func_ptr,DataA_Console_Opcode_sMenu::_OnRight
    D_END
.ENDPROC

;;; Initializes Zp_Current_sMenu_ptr, Ram_MenuRows_u8_arr, and
;;; Ram_MenuCols_u8_arr appropriately for an instruction opcode menu.
;;; @prereq Zp_Current_sMachine_ptr is initialized.
;;; @prereq Zp_MenuItem_u8 is initialized.
.EXPORT FuncA_Console_SetUpOpcodeMenu
.PROC FuncA_Console_SetUpOpcodeMenu
    bit Zp_LangWhole_u8
    bmi @original
    ldax #DataA_Console_Opcode_sMenu
    bit Zp_LangCode_u8
    bpl @setMenu
    ldax #DataA_Console_OpcodeJx_sMenu
    jmp @setMenu
    @original:
    ldax #DataA_Console_OpcodeEj_sMenu
    bit Zp_LangCode_u8
    bpl @setMenu
    ldax #DataA_Console_OpcodeEn_sMenu
    @setMenu:
    stax Zp_Current_sMenu_ptr
_SetColumnsForAllMenuItems:
    ldx #kMaxMenuItems - 1
    @loop:
    lda _Columns_u8_arr, x
    sta Ram_MenuCols_u8_arr, x
    dex
    bpl @loop
_SetRowsForMenuLeftColumn:
    ldx #0
    ;; Check if the BEEP opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpBeep
    beq @noBeepOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Beep
    inx
    @noBeepOpcode:
    ;; Check if the REST opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpRest
    beq @noRestOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Rest
    inx
    @noRestOpcode:
    ;; Check if the SYNC opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpSync
    beq @noSyncOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Sync
    inx
    @noSyncOpcode:
    ;; Check if the COPY opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpCopy
    beq @noCopyOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Copy
    inx
    @noCopyOpcode:
    ;; Check if the SKIP opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpSkip
    beq @noSkipOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Skip
    inx
    @noSkipOpcode:
    ;; Check if the GOTO opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpGoto
    beq @noGotoOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Goto
    inx
    @noGotoOpcode:
    ;; Check if this machine supports the MOVE opcode.
    ldy #sMachine::Flags_bMachine
    lda (Zp_Current_sMachine_ptr), y
    and #bMachine::MoveH | bMachine::MoveV
    beq @noMoveOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Move
    inx
    @noMoveOpcode:
    stx T0  ; num rows used in the left column, not counting "delete"
    ;; Put an entry for the EMPTY opcode on the last row of the menu.
    ldx Zp_ConsoleNumInstRows_u8
    dex
    stx Ram_MenuRows_u8_arr + eOpcode::Empty
_SetRowsForMenuRightColumn:
    ldx #0
    ;; The END opcode is always available.
    stx Ram_MenuRows_u8_arr + eOpcode::End
    inx
    ;; Check if the MUL opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpMul
    beq @noMulOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Mul
    inx
    @noMulOpcode:
    ;; Check if the ADD/SUB opcodes are unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpAddSub
    beq @noAddSubOpcodes
    stx Ram_MenuRows_u8_arr + eOpcode::Sub
    inx
    stx Ram_MenuRows_u8_arr + eOpcode::Add
    inx
    @noAddSubOpcodes:
    ;; Check if the TIL opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpTil
    beq @noTilOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Til
    inx
    @noTilOpcode:
    ;; Check if the IF opcode is unlocked.
    flag_bit Ram_ProgressFlags_arr, eFlag::UpgradeOpIf
    beq @noIfOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::If
    inx
    @noIfOpcode:
    ;; Check if this machine supports the ACT opcode.
    ldy #sMachine::Flags_bMachine
    lda (Zp_Current_sMachine_ptr), y
    .assert bMachine::Act = $80, error
    bpl @noActOpcode
    stx Ram_MenuRows_u8_arr + eOpcode::Act
    inx
    @noActOpcode:
_SetRowForRetOpcode:
    ;; (Easy version) The RET opcode is only available with the easy rules.
    bit Zp_EasyRules_u8
    bpl @noRetOpcode
    ;; Normally, put it on the last row, to the right of "delete".
    ldy Zp_ConsoleNumInstRows_u8
    dey
    cpx Zp_ConsoleNumInstRows_u8
    blt @setRetCol
    ;; If the right column is full, then use the left column instead.  If that's
    ;; full too, then there's no room for the RET opcode.
    cpy T0  ; num rows used in the left column, not counting "delete"
    beq @noRetOpcode
    ldy T0  ; num rows used in the left column, not counting "delete"
    lda #kOpcodeMenuLeftCol
    .assert kOpcodeMenuLeftCol = 0, error
    beq @storeRetCol  ; unconditional
    @setRetCol:
    bit Zp_LangCode_u8
    bmi @setRetRow  ; the original name is three tiles wide
    lda #kOpcodeMenuWideRetCol
    @storeRetCol:
    sta Ram_MenuCols_u8_arr + eOpcode::Nop
    @setRetRow:
    sty Ram_MenuRows_u8_arr + eOpcode::Nop
    @noRetOpcode:
_SelectDeleteInsteadOfNop:
    lda Zp_MenuItem_u8
    cmp #eOpcode::Nop
    bne @done
    ;; (Easy version) If this is a RET instruction, then keep it selected (if
    ;; the RET menu item is present).
    lda Ram_MenuRows_u8_arr + eOpcode::Nop
    bmi @delete
    jsr FuncA_Console_IsRetInstruction  ; returns Z
    bne @done
    @delete:
    lda #eOpcode::Empty
    sta Zp_MenuItem_u8
    @done:
    rts
_Columns_u8_arr:
    D_ARRAY .enum, eOpcode
    d_byte Empty, kOpcodeMenuLeftCol
    d_byte Copy,  kOpcodeMenuLeftCol
    d_byte Sync,  kOpcodeMenuLeftCol
    d_byte Add,   kOpcodeMenuRightCol
    d_byte Sub,   kOpcodeMenuRightCol
    d_byte Mul,   kOpcodeMenuRightCol
    d_byte Goto,  kOpcodeMenuLeftCol
    d_byte Skip,  kOpcodeMenuLeftCol
    d_byte If,    kOpcodeMenuRightCol
    d_byte Til,   kOpcodeMenuRightCol
    d_byte Act,   kOpcodeMenuRightCol
    d_byte Move,  kOpcodeMenuLeftCol
    d_byte Rest,  kOpcodeMenuLeftCol
    d_byte Beep,  kOpcodeMenuLeftCol
    d_byte End,   kOpcodeMenuRightCol
    d_byte Nop,   kOpcodeMenuRightCol
    D_END
.ENDPROC

;;;=========================================================================;;;
