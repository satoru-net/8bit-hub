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

.INCLUDE "charmap.inc"
.INCLUDE "console.inc"
.INCLUDE "cpu.inc"
.INCLUDE "fake.inc"
.INCLUDE "flag.inc"
.INCLUDE "hud.inc"
.INCLUDE "joypad.inc"
.INCLUDE "machine.inc"
.INCLUDE "machines/carriage.inc"
.INCLUDE "machines/emitter.inc"
.INCLUDE "machines/field.inc"
.INCLUDE "machines/lift.inc"
.INCLUDE "machines/multiplexer.inc"
.INCLUDE "machines/semaphore.inc"
.INCLUDE "machines/shared.inc"
.INCLUDE "macros.inc"
.INCLUDE "mmc3.inc"
.INCLUDE "ppu.inc"
.INCLUDE "program.inc"
.INCLUDE "window.inc"

.IMPORT FuncA_Console_AdjustAvatar
.IMPORT FuncA_Console_DrawInstructionCursor
.IMPORT FuncA_Console_WriteDiagramTransferDataForDiagram
.IMPORT FuncA_Objects_Draw1x1Shape
.IMPORT FuncA_Terrain_TransferTileColumn
.IMPORT FuncM_DrawObjectsForRoom
.IMPORT FuncM_ScrollTowardsGoalAndTickConsoleAndProgressTimer
.IMPORT Func_ClearRestOfOamAndProcessFrame
.IMPORT Func_PlaySfxWindowOpen
.IMPORT Func_ProcessFrame
.IMPORT Func_SetFlag
.IMPORT Func_TickProgressTimer
.IMPORT Func_Window_PrepareRowTransfer
.IMPORT Func_Window_ScrollUp
.IMPORT Func_Window_TransferBottomBorder
.IMPORT Func_Window_TransferClearRow
.IMPORT Main_Console_CloseWindow
.IMPORT Ppu_ChrObjAnnaNormal
.IMPORT Ppu_ChrObjBoss1
.IMPORT Ram_DeviceTarget_byte_arr
.IMPORT Ram_PpuTransfer_arr
.IMPORTZP Zp_ConsoleNeedsPower_u8
.IMPORTZP Zp_ConsoleNumInstRows_u8
.IMPORTZP Zp_FloatingHud_bHud
.IMPORTZP Zp_FrameCounter_u8
.IMPORTZP Zp_LangCode_u8
.IMPORTZP Zp_LangWhole_u8
.IMPORTZP Zp_P1ButtonsPressed_bJoypad
.IMPORTZP Zp_ShapePosX_i16
.IMPORTZP Zp_ShapePosY_i16
.IMPORTZP Zp_WindowNextRowToTransfer_u8
.IMPORTZP Zp_WindowTopGoal_u8
.IMPORTZP Zp_WindowTop_u8

;;;=========================================================================;;;

;;; The number of interior rows for a fake console window.
kFakeConsoleMessageRows = kMaxProgramLength / 2

;;; The width of the fake console message box, in tiles.
kFakeConsoleMessageCols = 19

;;; The eDiagram value to use for the "CoreDump" fake console.  The only thing
;;; that matters is that it have a first tile ID of $f0, so that it will use
;;; the proper row of tiles from the second half of Ppu_ChrObjBoss1.
.ASSERT kTileIdBgDiagramCarriageFirst = $f0, error
kDiagramCoreDump = eDiagram::Carriage

;;; The eDiagram value to use for the "Corrupted" fake console.  The only thing
;;; that matters is that it have a first tile ID of $f0, so that it will use
;;; the proper row of tiles from the first half of Ppu_ChrObjAnnaNormal.
.ASSERT kTileIdBgDiagramCarriageFirst = $f0, error
kDiagramCorrupted = eDiagram::Carriage

;;;=========================================================================;;;

.ZEROPAGE

;;; Which fake console is currently being used (if any).
Zp_Current_eFake: .res 1

;;;=========================================================================;;;

.SEGMENT "PRG8"

;;; Mode for using a fake console device.
;;; @prereq Rendering is enabled.
;;; @prereq Explore mode is initialized.
;;; @param X The fake console device index.
.EXPORT Main_FakeConsole_UseDevice
.PROC Main_FakeConsole_UseDevice
    jsr_prga FuncA_Console_InitFakeConsole
_GameLoop:
    jsr FuncM_DrawFakeConsoleObjectsAndProcessFrame
    jsr_prga FuncA_Console_ScrollWindowUpForFakeConsole  ; returns C
    bcs Main_FakeConsole_Message
    jsr FuncM_ScrollTowardsGoalAndTickConsoleAndProgressTimer
    jmp _GameLoop
.ENDPROC

;;; Mode for when a fake console window is open.
;;; @prereq Rendering is enabled.
;;; @prereq Explore mode is initialized.
;;; @prereq Zp_Current_eFake is initialized.
;;; @prereq The console window is fully visible.
.PROC Main_FakeConsole_Message
    lda #bHud::NoMachine | bHud::Hidden
    sta Zp_FloatingHud_bHud
_GameLoop:
    jsr_prga FuncA_Console_DrawFakeConsoleCursor
    jsr FuncM_DrawFakeConsoleObjectsAndProcessFrame
    jsr_prga FuncA_Terrain_TickFakeConsoleAndProgressTimer
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::AButton | bJoypad::BButton
    beq _GameLoop
    jmp Main_Console_CloseWindow
.ENDPROC

;;; Draws all objects that should be drawn in fake console mode, then calls
;;; Func_ClearRestOfOamAndProcessFrame.
;;; @prereq Zp_Current_eFake is initialized.
.PROC FuncM_DrawFakeConsoleObjectsAndProcessFrame
    jsr FuncM_DrawObjectsForRoom
    jsr_prga FuncA_Objects_DrawFakeMachineLight
    jmp Func_ClearRestOfOamAndProcessFrame
.ENDPROC

;;;=========================================================================;;;

.SEGMENT "PRGA_Console"

;;; Initializes fake console mode.
;;; @param X The fake console device index.
.PROC FuncA_Console_InitFakeConsole
    ;; Set the CHR0C bank for this fake console's diagram.
    ldy Ram_DeviceTarget_byte_arr, x
    sty Zp_Current_eFake
    lda _Chr0cBank_u8_arr, y
    cpy #kFirstDiagramFake
    blt @setBank
    ora Zp_LangWhole_u8  ; (Settings version)
    @setBank:
    tax
    main_chr0c x
    ;; Initialize Zp_ConsoleNumInstRows_u8, since some console utility
    ;; functions need it.
    lda #kFakeConsoleMessageRows
    sta Zp_ConsoleNumInstRows_u8
    ;; Write a non-zero value to Zp_ConsoleNeedsPower_u8 so that various
    ;; console functions won't try to treat this like a working machine.
    .assert kFakeConsoleMessageRows > 0, error
    sta Zp_ConsoleNeedsPower_u8
_InitWindow:
    lda #kScreenHeightPx - kConsoleWindowScrollSpeed
    sta Zp_WindowTop_u8
    lda #1
    sta Zp_WindowNextRowToTransfer_u8
    .linecont +
    lda #kScreenHeightPx - (kTileHeightPx * 2 + kWindowMarginBottomPx) - \
         kTileHeightPx * kFakeConsoleMessageRows
    .linecont -
    sta Zp_WindowTopGoal_u8
    jmp Func_PlaySfxWindowOpen
kFirstDiagramFake = eFake::EndThis  ; fakes before this don't use a diagram
.ASSERT eFake::CoreDump < eFake::EndThis, error
.ASSERT eFake::Corrupted < eFake::EndThis, error
_Chr0cBank_u8_arr:
    D_ARRAY .enum, eFake
    d_byte CoreDump,         <.bank(Ppu_ChrObjBoss1)      + 1  ; second half
    d_byte Corrupted,        <.bank(Ppu_ChrObjAnnaNormal) + 0  ; first half
    d_byte EndThis,          kChrBankDiagramCarriage
    d_byte InsufficientData, kChrBankDiagramMultiplexerPlatform
    d_byte IsThisEthical,    kChrBankDiagramField
    d_byte NoPower,          kChrBankDiagramLift
    d_byte NoResponse,       kChrBankDiagramSemaphoreComm
    D_END
.ENDPROC

;;; Scrolls the fake console window in a bit, and transfers PPU data as needed;
;;; call this each frame when the fake console window is opening.
;;; @prereq Zp_Current_eFake is initialized.
;;; @return C Set if the window is now fully scrolled in.
.PROC FuncA_Console_ScrollWindowUpForFakeConsole
    jsr FuncA_Console_AdjustAvatar
    jsr FuncA_Console_TransferNextWindowRowForFakeConsole
    lda #kConsoleWindowScrollSpeed  ; param: scroll by
    jmp Func_Window_ScrollUp  ; sets C if fully scrolled in
.ENDPROC

;;; Transfers the next console window row (if any) that still needs to be
;;; transferred to the PPU.
;;; @prereq Zp_Current_eFake is initialized.
.PROC FuncA_Console_TransferNextWindowRowForFakeConsole
    ldy Zp_WindowNextRowToTransfer_u8
    dey
    cpy #kFakeConsoleMessageRows
    blt _Interior
    beq _BottomBorder
    cpy #kWindowMaxNumRows - 1
    blt _BottomMargin
    rts
_BottomMargin:
    jmp Func_Window_TransferClearRow
_BottomBorder:
    jmp Func_Window_TransferBottomBorder
_Interior:
    jsr Func_Window_PrepareRowTransfer  ; returns X
    ;; Draw margins, borders, and column separators:
    lda #' '
    sta Ram_PpuTransfer_arr, x
    sta Ram_PpuTransfer_arr + kScreenWidthTiles - 1, x
    lda #kTileIdBgWindowVert
    sta Ram_PpuTransfer_arr + 1, x
    sta Ram_PpuTransfer_arr + 21, x
    sta Ram_PpuTransfer_arr + kScreenWidthTiles - 2, x
_Message:
    inx
    inx
    ldy Zp_WindowNextRowToTransfer_u8
    dey
    dey  ; param: status box row
    jsr FuncA_Console_WriteFakeConsoleMessageTransferData
    inx
_DrawStatus:
    ldy Zp_Current_eFake
    lda _Fake_eDiagram, y  ; param: eDiagram value
    ;; Draw the status box.
    ldy Zp_WindowNextRowToTransfer_u8
    dey
    dey  ; param: status box row
    jmp FuncA_Console_WriteDiagramTransferDataForDiagram
_Fake_eDiagram:
    D_ARRAY .enum, eFake
    d_byte CoreDump,         kDiagramCoreDump
    d_byte Corrupted,        kDiagramCorrupted
    d_byte EndThis,          eDiagram::Carriage
    d_byte InsufficientData, eDiagram::MultiplexerPlatform
    d_byte IsThisEthical,    eDiagram::Field
    d_byte NoPower,          eDiagram::Lift
    d_byte NoResponse,       eDiagram::SemaphoreComm
    D_END
.ENDPROC

;;; Writes kFakeConsoleMessageCols bytes into a PPU transfer entry with the
;;; tile IDs of the specified row of the current fake console message box.
;;; @prereq Zp_Current_eFake is initialized.
;;; @param X PPU transfer array index within an entry's data.
;;; @param Y The console interior row to transfer (0-7).
;;; @return X Updated PPU transfer array index.
.PROC FuncA_Console_WriteFakeConsoleMessageTransferData
    ;; Compute the byte index into the array for the pointer to the data for
    ;; this row (first asserting that the calculation won't overflow).
    .assert eFake::NUM_VALUES * kFakeConsoleMessageRows <= $100, error
    sty T0  ; interior row
    lda Zp_Current_eFake
    .assert kFakeConsoleMessageRows = 8, error
    mul #8
    adc T0  ; interior row (carry is already clear from mul)
    mul #kSizeofAddr
    tay  ; byte index into array
    ;; Copy the pointer into T1T0, depending on the language setting.
    bit Zp_LangWhole_u8
    bmi @original
    bit Zp_LangCode_u8
    bmi @originalCode
    lda DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr + 0, y
    sta T0  ; data pointer (lo)
    lda DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr + 1, y
    sta T1  ; data pointer (hi)
    jmp @copy
    @originalCode:
    lda DataA_Console_FakeMessageJx_u8_arr19_ptr_arr8_arr + 0, y
    sta T0  ; data pointer (lo)
    lda DataA_Console_FakeMessageJx_u8_arr19_ptr_arr8_arr + 1, y
    sta T1  ; data pointer (hi)
    jmp @copy
    @original:
    bit Zp_LangCode_u8
    bmi @originalAll
    ;; Only these two messages contain any instruction names.
    lda Zp_Current_eFake
    cmp #eFake::Corrupted
    beq @japaneseCode
    cmp #eFake::EndThis
    bne @originalAll
    @japaneseCode:
    .linecont +
    lda DataA_Console_FakeMessageEj_u8_arr19_ptr_arr8_arr - \
        kSizeofAddr * 8 * eFake::Corrupted + 0, y
    sta T0  ; data pointer (lo)
    lda DataA_Console_FakeMessageEj_u8_arr19_ptr_arr8_arr - \
        kSizeofAddr * 8 * eFake::Corrupted + 1, y
    sta T1  ; data pointer (hi)
    .linecont -
    jmp @copy
    @originalAll:
    lda DataA_Console_FakeMessageEn_u8_arr19_ptr_arr8_arr + 0, y
    sta T0  ; data pointer (lo)
    lda DataA_Console_FakeMessageEn_u8_arr19_ptr_arr8_arr + 1, y
    sta T1  ; data pointer (hi)
    @copy:
    ;; Copy the data into the PPU transfer array.
    ldy #0
    @loop:
    lda (T1T0), y
    sta Ram_PpuTransfer_arr, x
    inx
    iny
    cpy #kFakeConsoleMessageCols
    blt @loop
    rts
.ENDPROC

;;; Maps from eFake values to arrays (of length kFakeConsoleMessageRows) of
;;; pointers to tile data for each row of the message for that fake console.
.ASSERT kFakeConsoleMessageCols = 19, error
.ASSERT kFakeConsoleMessageRows = 8, error
.PROC DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr
    D_ARRAY .enum, eFake, kSizeofAddr * 8
    d_byte CoreDump
    .addr _CoreDump0_u8_arr19
    .addr _CoreDump1_u8_arr19
    .addr _CoreDump2_u8_arr19
    .addr _CoreDump3_u8_arr19
    .addr _CoreDump4_u8_arr19
    .addr _CoreDump5_u8_arr19
    .addr _CoreDump6_u8_arr19
    .addr _CoreDump7_u8_arr19
    d_byte Corrupted
    .addr _Corrupted0_u8_arr19
    .addr _Corrupted1_u8_arr19
    .addr _Corrupted2_u8_arr19
    .addr _Corrupted3_u8_arr19
    .addr _Corrupted4_u8_arr19
    .addr _Corrupted5_u8_arr19
    .addr _Corrupted6_u8_arr19
    .addr _Corrupted7_u8_arr19
    d_byte EndThis
    .addr _EndThis0_u8_arr19
    .addr _EndThis1_u8_arr19
    .addr _EndThis2_u8_arr19
    .addr _EndThis3_u8_arr19
    .addr _EndThis4_u8_arr19
    .addr _EndThis5_u8_arr19
    .addr _EndThis6_u8_arr19
    .addr _EndThis7_u8_arr19
    d_byte InsufficientData
    .addr _CoreDump0_u8_arr19
    .addr _CoreDump1_u8_arr19
    .addr _CoreDump2_u8_arr19
    .addr _InsufficientData3_u8_arr19
    .addr _InsufficientData4_u8_arr19
    .addr _InsufficientData5_u8_arr19
    .addr _CoreDump6_u8_arr19
    .addr _CoreDump7_u8_arr19
    d_byte IsThisEthical
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    .addr _IsThisEthical2_u8_arr19
    .addr _IsThisEthical3_u8_arr19
    .addr _IsThisEthical4_u8_arr19
    .addr _IsThisEthical5_u8_arr19
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    d_byte NoPower
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    .addr _NoPower3_u8_arr19
    .addr _NoPower4_u8_arr19
    .addr _NoPower5_u8_arr19
    .addr _NoPower5_u8_arr19
    .addr _NoPower5_u8_arr19
    d_byte NoResponse
    .addr _NoResponse0_u8_arr19
    .addr _NoResponse1_u8_arr19
    .addr _NoResponse2_u8_arr19
    .addr _Blank_u8_arr19
    .addr _NoResponse4_u8_arr19
    .addr _NoResponse5_u8_arr19
    .addr _NoResponse6_u8_arr19
    .addr _NoResponse7_u8_arr19
    D_END
_Blank_u8_arr19:
:   .byte "                   "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump0_u8_arr19:
:   .byte "0:       ", kTileIdBgWindowVert, "8:       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump1_u8_arr19:
:   .byte "1:       ", kTileIdBgWindowVert, "9:       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump2_u8_arr19:
:   .byte "2:       ", kTileIdBgWindowVert, '0' + 10, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump3_u8_arr19:
:   .byte "3: ", $90, $a1, $81, $92, $86, " ", kTileIdBgWindowVert, '0' + 11, ": ", $bd, $b4, "    "  ; (Japanese version) "FATAL", "CORE"
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump4_u8_arr19:
:   .byte "4: ", $b7, $33, "-   ", kTileIdBgWindowVert, '0' + 12, ": ", $21, $b2, $38, $2c, $b3, " "  ; (Japanese version) "ERROR", "DUMP"
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump5_u8_arr19:
:   .byte "5:       ", kTileIdBgWindowVert, '0' + 13, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump6_u8_arr19:
:   .byte "6:       ", kTileIdBgWindowVert, '0' + 14, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump7_u8_arr19:
:   .byte "7:       ", kTileIdBgWindowVert, '0' + 15, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted0_u8_arr19:
:   .byte "0:", $82, $89, $b2, $96, " ", kTileIdBgArrowUp, "?", kTileIdBgWindowVert, "8:!", $9b, $b2, "  ", '0' + 11, ":"  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted1_u8_arr19:
:   .byte "1:", $9e, $92, $b2, " YYY", kTileIdBgWindowVert, "9:", $a2, $8b, " Y>0 "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted2_u8_arr19:
:   .byte "2 ", $80, $ab, $8d, $aa, "   ", kTileIdBgWindowVert, "A:", $82, $89, $b2, $87, "7", kTileIdBgArrowDown, " "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted3_u8_arr19:
:   .byte "3:", $80, $ab, $8d, $a8, " ", kTileIdBgArrowRight, " ", kTileIdBgWindowVert, '0' + 11, ":", $a2, $8b, " R=0>"  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted4_u8_arr19:
:   .byte "4:", $8b, $a2, " L", kTileIdBgCmpNe, "00", kTileIdBgWindowVert, '0' + 12, ":", $93, $9b, $b2, " 4  "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted5_u8_arr19:
:   .byte "5:", $9b, $b2, $9b, $b2, " 9 ", kTileIdBgWindowVert, "D:", $91, "9", $82, "    "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted6_u8_arr19:
:   .byte "-:", $a2, $8b, " Y<7 ", kTileIdBgWindowVert, "X:R", kTileIdBgArrowLeft, kTileIdBgArrowRight, "L   "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted7_u8_arr19:
:   .byte "7:", $82, $89, $b2, "0", kTileIdBgArrowLeft, kTileIdBgArrowUp, kTileIdBgArrowRight, kTileIdBgWindowVert, '0' + 15, ":", $89, $aa, $8c, "    "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis0_u8_arr19:
:   .byte "0:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, "8:", $84, $ab, $a7, "    "  ; (Japanese version) "END"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis1_u8_arr19:
:   .byte "1:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, "9:", $84, $ab, $a7, "    "  ; (Japanese version) "END"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis2_u8_arr19:
:   .byte "2:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 10, ":", $84, $ab, $a7, "    "  ; (Japanese version) "END"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis3_u8_arr19:
:   .byte "3:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 11, ":", $84, $ab, $a7, "    "  ; (Japanese version) "END"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis4_u8_arr19:
:   .byte "4:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 12, ":", $84, $ab, $a7, "    "  ; (Japanese version) "END"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis5_u8_arr19:
:   .byte "5:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 13, ":", $84, $ab, $a7, "    "  ; (Japanese version) "END"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis6_u8_arr19:
:   .byte "6:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 14, ":", $89, $a9, $ac, ",   "  ; (Japanese version) "END", "THIS,"
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis7_u8_arr19:
:   .byte "7:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 15, ":", $84, $97, $85, $b2, $81, "  "  ; (Japanese version) "END", "PLEASE"
    .assert * - :- = kFakeConsoleMessageCols, error
_InsufficientData3_u8_arr19:
:   .byte $b7, $33, "-: ", $81, $9f, $98, " ", $80, $a8, "        "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_InsufficientData4_u8_arr19:
:   .byte $8d, $86, $95, $ad, $ac, " ", $99, $8f, $8c, "          "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_InsufficientData5_u8_arr19:
:   .byte $24, $b2, "-", $21, $85, $b2, " ", $8f, $a7, $94, $81, $1c, "       "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical2_u8_arr19:
:   .byte $9b, $b2, $ad, $9d, $b3, $82, " ", $b7, $33, "-:        "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical3_u8_arr19:
:   .byte "  ", $89, $a9, $99, " ", $a7, $ad, $a7, $92, $86, $85, "?      "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical4_u8_arr19:
:   .byte $99, " ", $a4, $82, $89, $82, $94, "            "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical5_u8_arr19:
:   .byte $a1, $81, $a9, $81, $92, $b2, $99, " ", $94, $81, $1c, "        "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoPower3_u8_arr19:
:   .byte "  ", $b7, $33, "-: ", $92, $b2, $ad, $88, $b2, $ad, " ", $94, $8b, "   "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoPower4_u8_arr19:
:   .byte "    ", $85, $81, $aa, " 9999       "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoPower5_u8_arr19:
:   .byte "9999999999999999999"
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse0_u8_arr19:
:   .byte $b7, $33, "-: ", $be, "-", $2a, $b2, "-", $85, $a6, "       "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse1_u8_arr19:
:   .byte $9c, $ad, $8b, $ad, $85, $b2, " ", $94, $81, "          "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse2_u8_arr19:
:   .byte "2280-05-31 ", $85, $a6, "      "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse4_u8_arr19:
:   .byte $8b, $8c, $82, $92, $86, " ", $2a, $b2, $39, $bb, $b8, $2c, "       "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse5_u8_arr19:
:   .byte $32, "-", $25, $b2, ": ", $91, $86, $b2, $98, " ", $2b, $b3, $38, $bb, $b2, "   "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse6_u8_arr19:
:   .byte "8589934592 ", $9a, $b2, $b1, $82, $89, $b2, "  "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse7_u8_arr19:
:   .byte "<", $a3, $87, " 272", $97, $ad, ">         "  ; (Japanese version)
    .assert * - :- = kFakeConsoleMessageCols, error
.ENDPROC

;;; (Settings version) The same, but with the original instruction names.
.PROC DataA_Console_FakeMessageJx_u8_arr19_ptr_arr8_arr
    D_ARRAY .enum, eFake, kSizeofAddr * 8
    d_byte CoreDump
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump0_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump1_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump2_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump3_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump6_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump7_u8_arr19
    d_byte Corrupted
    .addr _Corrupted0_u8_arr19
    .addr _Corrupted1_u8_arr19
    .addr _Corrupted2_u8_arr19
    .addr _Corrupted3_u8_arr19
    .addr _Corrupted4_u8_arr19
    .addr _Corrupted5_u8_arr19
    .addr _Corrupted6_u8_arr19
    .addr _Corrupted7_u8_arr19
    d_byte EndThis
    .addr _EndThis0_u8_arr19
    .addr _EndThis1_u8_arr19
    .addr _EndThis2_u8_arr19
    .addr _EndThis3_u8_arr19
    .addr _EndThis4_u8_arr19
    .addr _EndThis5_u8_arr19
    .addr _EndThis6_u8_arr19
    .addr _EndThis7_u8_arr19
    d_byte InsufficientData
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump0_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump1_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump2_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_InsufficientData3_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_InsufficientData4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_InsufficientData5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump6_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_CoreDump7_u8_arr19
    d_byte IsThisEthical
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_IsThisEthical2_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_IsThisEthical3_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_IsThisEthical4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_IsThisEthical5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    d_byte NoPower
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoPower3_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoPower4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoPower5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoPower5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoPower5_u8_arr19
    d_byte NoResponse
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse0_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse1_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse2_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Blank_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse6_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_NoResponse7_u8_arr19
    D_END
_Corrupted0_u8_arr19:
:   .byte "0:MOZE ", kTileIdBgArrowUp, "?", kTileIdBgWindowVert
    .byte "8:!OTO ", '0' + 11, ":"
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted1_u8_arr19:
:   .byte "1:TIL YYY", kTileIdBgWindowVert
    .byte "9:IF Y>0 "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted2_u8_arr19:
:   .byte "2 SYMC   ", kTileIdBgWindowVert
    .byte "A:MOVE7", kTileIdBgArrowDown, " "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted3_u8_arr19:
:   .byte "3:SYNC ", kTileIdBgArrowRight, " ", kTileIdBgWindowVert
    .byte '0' + 11, ":IF R=0>"
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted4_u8_arr19:
:   .byte "4:FI L", kTileIdBgCmpNe, "00", kTileIdBgWindowVert
    .byte '0' + 12, ":GOTO 4 "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted5_u8_arr19:
:   .byte "5:GOGO 9 ", kTileIdBgWindowVert
    .byte "D:A9T    "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted6_u8_arr19:
:   .byte "-:IF Y<7 ", kTileIdBgWindowVert
    .byte "X:R", kTileIdBgArrowLeft, kTileIdBgArrowRight, "L   "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted7_u8_arr19:
:   .byte "7:M0VE", kTileIdBgArrowLeft, kTileIdBgArrowUp, kTileIdBgArrowRight
    .byte kTileIdBgWindowVert, '0' + 15, ":KILL   "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis0_u8_arr19:
:   .byte "0:END    ", kTileIdBgWindowVert, "8:END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis1_u8_arr19:
:   .byte "1:END    ", kTileIdBgWindowVert, "9:END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis2_u8_arr19:
:   .byte "2:END    ", kTileIdBgWindowVert, '0' + 10, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis3_u8_arr19:
:   .byte "3:END    ", kTileIdBgWindowVert, '0' + 11, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis4_u8_arr19:
:   .byte "4:END    ", kTileIdBgWindowVert, '0' + 12, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis5_u8_arr19:
:   .byte "5:END    ", kTileIdBgWindowVert, '0' + 13, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis6_u8_arr19:
:   .byte "6:END    ", kTileIdBgWindowVert, '0' + 14, ":THIS,  "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis7_u8_arr19:
:   .byte "7:END    ", kTileIdBgWindowVert, '0' + 15, ":PLEASE "
    .assert * - :- = kFakeConsoleMessageCols, error
.ENDPROC

;;; (Settings version) The original English messages with Japanese instruction
;;; names.  This is only for the Corrupted and EndThis messages.
.PROC DataA_Console_FakeMessageEj_u8_arr19_ptr_arr8_arr
    .assert eFake::EndThis = eFake::Corrupted + 1, error
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted0_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted1_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted2_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted3_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted5_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted6_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_Corrupted7_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_EndThis0_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_EndThis1_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_EndThis2_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_EndThis3_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_EndThis4_u8_arr19
    .addr DataA_Console_FakeMessage_u8_arr19_ptr_arr8_arr::_EndThis5_u8_arr19
    .addr _EndThis6_u8_arr19
    .addr _EndThis7_u8_arr19
_EndThis6_u8_arr19:
:   .byte "6:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 14, ":THIS,  "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis7_u8_arr19:
:   .byte "7:", $84, $ab, $a7, "    ", kTileIdBgWindowVert, '0' + 15, ":PLEASE "
    .assert * - :- = kFakeConsoleMessageCols, error
.ENDPROC

;;; (Settings version) The original English messages.
.PROC DataA_Console_FakeMessageEn_u8_arr19_ptr_arr8_arr
    D_ARRAY .enum, eFake, kSizeofAddr * 8
    d_byte CoreDump
    .addr _CoreDump0_u8_arr19
    .addr _CoreDump1_u8_arr19
    .addr _CoreDump2_u8_arr19
    .addr _CoreDump3_u8_arr19
    .addr _CoreDump4_u8_arr19
    .addr _CoreDump5_u8_arr19
    .addr _CoreDump6_u8_arr19
    .addr _CoreDump7_u8_arr19
    d_byte Corrupted
    .addr _Corrupted0_u8_arr19
    .addr _Corrupted1_u8_arr19
    .addr _Corrupted2_u8_arr19
    .addr _Corrupted3_u8_arr19
    .addr _Corrupted4_u8_arr19
    .addr _Corrupted5_u8_arr19
    .addr _Corrupted6_u8_arr19
    .addr _Corrupted7_u8_arr19
    d_byte EndThis
    .addr _EndThis0_u8_arr19
    .addr _EndThis1_u8_arr19
    .addr _EndThis2_u8_arr19
    .addr _EndThis3_u8_arr19
    .addr _EndThis4_u8_arr19
    .addr _EndThis5_u8_arr19
    .addr _EndThis6_u8_arr19
    .addr _EndThis7_u8_arr19
    d_byte InsufficientData
    .addr _CoreDump0_u8_arr19
    .addr _CoreDump1_u8_arr19
    .addr _CoreDump2_u8_arr19
    .addr _InsufficientData3_u8_arr19
    .addr _InsufficientData4_u8_arr19
    .addr _InsufficientData5_u8_arr19
    .addr _CoreDump6_u8_arr19
    .addr _CoreDump7_u8_arr19
    d_byte IsThisEthical
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    .addr _IsThisEthical2_u8_arr19
    .addr _IsThisEthical3_u8_arr19
    .addr _IsThisEthical4_u8_arr19
    .addr _IsThisEthical5_u8_arr19
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    d_byte NoPower
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    .addr _Blank_u8_arr19
    .addr _NoPower3_u8_arr19
    .addr _NoPower4_u8_arr19
    .addr _NoPower5_u8_arr19
    .addr _NoPower5_u8_arr19
    .addr _NoPower5_u8_arr19
    d_byte NoResponse
    .addr _NoResponse0_u8_arr19
    .addr _NoResponse1_u8_arr19
    .addr _NoResponse2_u8_arr19
    .addr _Blank_u8_arr19
    .addr _NoResponse4_u8_arr19
    .addr _NoResponse5_u8_arr19
    .addr _NoResponse6_u8_arr19
    .addr _NoResponse7_u8_arr19
    D_END
_Blank_u8_arr19:
:   .byte "                   "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump0_u8_arr19:
:   .byte "0:       ", kTileIdBgWindowVert, "8:       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump1_u8_arr19:
:   .byte "1:       ", kTileIdBgWindowVert, "9:       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump2_u8_arr19:
:   .byte "2:       ", kTileIdBgWindowVert, '0' + 10, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump3_u8_arr19:
:   .byte "3: FATAL ", kTileIdBgWindowVert, '0' + 11, ": CORE  "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump4_u8_arr19:
:   .byte "4: ERROR ", kTileIdBgWindowVert, '0' + 12, ": DUMP  "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump5_u8_arr19:
:   .byte "5:       ", kTileIdBgWindowVert, '0' + 13, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump6_u8_arr19:
:   .byte "6:       ", kTileIdBgWindowVert, '0' + 14, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_CoreDump7_u8_arr19:
:   .byte "7:       ", kTileIdBgWindowVert, '0' + 15, ":       "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted0_u8_arr19:
:   .byte "0:MOzE ", kTileIdBgArrowUp, "?", kTileIdBgWindowVert
    .byte "8:!OTO ", '0' + 11, ":"
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted1_u8_arr19:
:   .byte "1:TIL YYY", kTileIdBgWindowVert
    .byte "9:IF Y>0 "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted2_u8_arr19:
:   .byte "2 SYmC   ", kTileIdBgWindowVert
    .byte "A:MOVE7", kTileIdBgArrowDown, " "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted3_u8_arr19:
:   .byte "3:SYNC ", kTileIdBgArrowRight, " ", kTileIdBgWindowVert
    .byte '0' + 11, ":IF r=0>"
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted4_u8_arr19:
:   .byte "4:FI L", kTileIdBgCmpNe, "00", kTileIdBgWindowVert
    .byte '0' + 12, ":GOTO 4 "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted5_u8_arr19:
:   .byte "5:GOGO 9 ", kTileIdBgWindowVert
    .byte "d:A9T    "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted6_u8_arr19:
:   .byte "-:IF Y<7 ", kTileIdBgWindowVert
    .byte "X:R", kTileIdBgArrowLeft, kTileIdBgArrowRight, "L   "
    .assert * - :- = kFakeConsoleMessageCols, error
_Corrupted7_u8_arr19:
:   .byte "7:m0VE", kTileIdBgArrowLeft, kTileIdBgArrowUp, kTileIdBgArrowRight
    .byte kTileIdBgWindowVert, '0' + 15, ":KILL   "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis0_u8_arr19:
:   .byte "0:END    ", kTileIdBgWindowVert, "8:END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis1_u8_arr19:
:   .byte "1:END    ", kTileIdBgWindowVert, "9:END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis2_u8_arr19:
:   .byte "2:END    ", kTileIdBgWindowVert, '0' + 10, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis3_u8_arr19:
:   .byte "3:END    ", kTileIdBgWindowVert, '0' + 11, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis4_u8_arr19:
:   .byte "4:END    ", kTileIdBgWindowVert, '0' + 12, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis5_u8_arr19:
:   .byte "5:END    ", kTileIdBgWindowVert, '0' + 13, ":END    "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis6_u8_arr19:
:   .byte "6:END    ", kTileIdBgWindowVert, '0' + 14, ":THIS,  "
    .assert * - :- = kFakeConsoleMessageCols, error
_EndThis7_u8_arr19:
:   .byte "7:END    ", kTileIdBgWindowVert, '0' + 15, ":PLEASE "
    .assert * - :- = kFakeConsoleMessageCols, error
_InsufficientData3_u8_arr19:
:   .byte "ERROR: INSUFFICIENT"
    .assert * - :- = kFakeConsoleMessageCols, error
_InsufficientData4_u8_arr19:
:   .byte "DATA FOR MEANINGFUL"
    .assert * - :- = kFakeConsoleMessageCols, error
_InsufficientData5_u8_arr19:
:   .byte "RESPONSIBILITY.    "
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical2_u8_arr19:
:   .byte "SYNTAX ERROR:      "
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical3_u8_arr19:
:   .byte " `Is this ethical?'"
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical4_u8_arr19:
:   .byte "IS NOT A VALID     "
    .assert * - :- = kFakeConsoleMessageCols, error
_IsThisEthical5_u8_arr19:
:   .byte "INSTRUCTION.       "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoPower3_u8_arr19:
:   .byte "  ERROR: NO POWER  "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoPower4_u8_arr19:
:   .byte "    ON CIRCUIT 9999"
    .assert * - :- = kFakeConsoleMessageCols, error
_NoPower5_u8_arr19:
:   .byte "9999999999999999999"
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse0_u8_arr19:
:   .byte "ERROR: NO RESPONSE "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse1_u8_arr19:
:   .byte "FROM REMOTE SERVER "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse2_u8_arr19:
:   .byte "SINCE 2280-05-31   "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse4_u8_arr19:
:   .byte "EXPONENTIAL BACKOFF"
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse5_u8_arr19:
:   .byte "MODE: NEXT PING IN "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse6_u8_arr19:
:   .byte "8589934592 SECONDS "
    .assert * - :- = kFakeConsoleMessageCols, error
_NoResponse7_u8_arr19:
:   .byte "<APPROX. 272 YEARS>"
    .assert * - :- = kFakeConsoleMessageCols, error
.ENDPROC

;;; Draws the cursor (if any) for the current fake console window.
;;; @prereq Zp_Current_eFake is initialized.
;;; @prereq Zp_ConsoleNumInstRows_u8 is initialized.
.PROC FuncA_Console_DrawFakeConsoleCursor
    lda Zp_FrameCounter_u8
    ldy Zp_Current_eFake
    cpy #eFake::EndThis
    beq _EndThis
    cpy #eFake::Corrupted
    bne _NoCursor
_Corrupted:
    and #$10
    bne _NoCursor
    ldx #15
    bpl _DrawCursor  ; unconditional
_EndThis:
    and #$04
    bne _NoCursor
    tax     ; param: instruction number (zero)
_DrawCursor:
    lda #0  ; param: diminished bool
    jmp FuncA_Console_DrawInstructionCursor
_NoCursor:
    rts
.ENDPROC

;;;=========================================================================;;;

.SEGMENT "PRGA_Terrain"

;;; Called each frame while a fake console window is fully open.  Ticks the
;;; progress timer, and also makes the orc tank in the ShadowOffice room appear
;;; the first time the CoreDump fake console is used.
;;; @prereq Zp_Current_eFake is initialized.
.PROC FuncA_Terrain_TickFakeConsoleAndProgressTimer
    jsr Func_TickProgressTimer
_RevealOrc:
    ;; Do nothing unless this is the CoreDump fake console.
    lda Zp_Current_eFake
    .assert eFake::CoreDump = 0, error
    bne @done
    ;; Set the ShadowOfficeRemovedWall flag; do nothing else if it was already
    ;; set.
    ldx #eFlag::ShadowOfficeRemovedWall  ; param: flag
    jsr Func_SetFlag  ; sets C if flag was already set
    bcs @done
    ;; Restore the original terrain tiles for the six room tile columns from 12
    ;; through 17.  To avoid overflowing the PPU buffer, just do one tile
    ;; column per frame.
    lda #12  ; param: room tile col
    sta T2  ; next room tile col
    @loop:
    jsr FuncA_Terrain_TransferTileColumn  ; preserves T2+
    jsr Func_ProcessFrame  ; preserves T0+
    inc T2  ; next room tile col
    lda T2  ; param: next room tile col
    cmp #18
    blt @loop
    @done:
    rts
.ENDPROC

;;;=========================================================================;;;

.SEGMENT "PRGA_Objects"

;;; Draws the fake machine light for when a fake console window is open.
;;; @prereq Zp_Current_eFake is initialized.
.PROC FuncA_Objects_DrawFakeMachineLight
    ldx Zp_Current_eFake
    lda _ShapeX_u8_arr, x
    sta Zp_ShapePosX_i16 + 0
    lda _ShapeY_u8_arr, x
    sta Zp_ShapePosY_i16 + 0
    lda #0
    sta Zp_ShapePosX_i16 + 1
    sta Zp_ShapePosY_i16 + 1
    ldy #kPaletteObjMachineLight  ; param: objects flags
    lda #kTileIdObjEmitterLight  ; param: tile ID
    jmp FuncA_Objects_Draw1x1Shape
_ShapeX_u8_arr:
    D_ARRAY .enum, eFake
    d_byte CoreDump,         $60
    d_byte Corrupted,        $47
    d_byte EndThis,          $47
    d_byte InsufficientData, $a0
    d_byte IsThisEthical,    $d0
    d_byte NoPower,          $77
    d_byte NoResponse,       $e0
    D_END
_ShapeY_u8_arr:
    D_ARRAY .enum, eFake
    d_byte CoreDump,         $80
    d_byte Corrupted,        $a0
    d_byte EndThis,          $37
    d_byte InsufficientData, $c0
    d_byte IsThisEthical,    $40
    d_byte NoPower,          $67
    d_byte NoResponse,       $20
    D_END
.ENDPROC

;;;=========================================================================;;;
