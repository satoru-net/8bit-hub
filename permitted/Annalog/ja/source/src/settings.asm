;;;=========================================================================;;;
;;; (Settings version) The language settings screen.                           ;;;
;;; Annalog is Copyright 2022 Matthew D. Steele, GNU GPL v3 or later.         ;;;
;;;=========================================================================;;;

.INCLUDE "charmap.inc"
.INCLUDE "cpu.inc"
.INCLUDE "joypad.inc"
.INCLUDE "lang.inc"
.INCLUDE "macros.inc"
.INCLUDE "mmc3.inc"
.INCLUDE "ppu.inc"

.IMPORT FuncC_Title_ClearNametableTiles
.IMPORT Func_BufferPpuTransfer
.IMPORT Func_ClearRestOfOam
.IMPORT Func_ClearRestOfOamAndProcessFrame
.IMPORT Func_DirectPpuTransfer
.IMPORT Func_FadeInFromBlackToNormal
.IMPORT Func_FadeOutToBlack
.IMPORT Func_FillUpperAttributeTable
.IMPORT Func_PlaySfxMenuConfirm
.IMPORT Func_PlaySfxMenuMove
.IMPORT Func_Window_Disable
.IMPORT MainC_Title_Menu
.IMPORT Ppu_ChrBgFontKana
.IMPORT Ppu_ChrBgFontLower
.IMPORT Ppu_ChrBgFontLowerJa
.IMPORT Ppu_ChrBgFontUpperJa
.IMPORT Ram_PpuTransfer_arr
.IMPORT Sram_Language_u8
.IMPORTZP Zp_Chr04Bank_u8
.IMPORTZP Zp_LangCode_u8
.IMPORTZP Zp_LangWhole_u8
.IMPORTZP Zp_P1ButtonsPressed_bJoypad
.IMPORTZP Zp_PpuScrollX_u8
.IMPORTZP Zp_PpuScrollY_u8
.IMPORTZP Zp_PpuTransferLen_u8
.IMPORTZP Zp_Render_bPpuMask
.IMPORTZP Zp_RoomState

;;;=========================================================================;;;

;;; The language choices (rows) on the settings screen.
.ENUM eSetting
    Japanese  ; everything is in Japanese
    English   ; everything is in the original English
    CodeOnly  ; only the instruction names are in the original English
    NUM_VALUES
.ENDENUM

;;; The nametable tile row for the first choice, and the number of tile rows
;;; between choices.
kSettingsFirstRow  = 10
kSettingsRowStride = 3

;;; The nametable tile column for the arrow that points at the current choice.
kSettingsArrowCol = 9

;;; The nametable tile row for the example instruction names (just below the
;;; CodeOnly choice), and the tile columns for the two names and the arrow
;;; between them.
kExampleRow         = kSettingsFirstRow + kSettingsRowStride * 2 + 2
kExampleJapaneseCol = 16
kExampleArrowCol    = 21
kExampleOriginalCol = 23
kExampleNameLength  = 4
;;; The number of tiles from the start of the first name to the end of the
;;; second one.
.DEFINE kExampleTotalLength 11
.ASSERT kExampleOriginalCol - kExampleJapaneseCol + kExampleNameLength = kExampleTotalLength, error

;;; How long to show each example, in frames.
kExampleFrames = 90

;;; State data for the settings screen.
.STRUCT sState
    Current_eSetting .byte
    ;; The instruction name that is currently shown as an example, and the
    ;; number of frames until the next one is shown.
    ExampleIndex_u8  .byte
    ExampleTimer_u8  .byte
.ENDSTRUCT
Zp_Settings_sState := Zp_RoomState

;;;=========================================================================;;;

.SEGMENT "PRGC_Title"

;;; Sets Zp_LangWhole_u8 and Zp_LangCode_u8 from Sram_Language_u8.
;;; @thread RESET
.EXPORT FuncC_Title_LoadLanguage
.PROC FuncC_Title_LoadLanguage
    lda Sram_Language_u8
    tay
    and #kLangMagicMask
    cmp #kLangMagic
    beq @valid
    ldy #0  ; all Japanese
    @valid:
    tya  ; param: bLang value
    fall FuncC_Title_SetLanguage
.ENDPROC

;;; Sets Zp_LangWhole_u8 and Zp_LangCode_u8 from the given bLang value.
;;; @param A The bLang value.
.PROC FuncC_Title_SetLanguage
    .assert bLang::WholeOriginal = 1, error
    .assert bLang::CodeOriginal = 2, error
    lsr a  ; now C is WholeOriginal
    tay
    lda #0
    ror a
    sta Zp_LangWhole_u8
    tya
    lsr a  ; now C is CodeOriginal
    lda #0
    ror a
    ora Zp_LangWhole_u8  ; if everything is original, then the code is too
    sta Zp_LangCode_u8
    rts
.ENDPROC

;;; The PPU transfer entries for the text on the settings screen.
.PROC DataC_Title_SettingsText_sXfer_arr
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 3 + 14
    .byte 4
    .byte $8d, $ae, $92, $81  ; "せってい"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 6 + 10
    .byte 12
    .byte "-", $88, $b2, $ad, $89, $b2, " ", $8d, $ae, $92, $81, "-"  ; "ーげんご せっていー"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 10 + 11
    .byte 5
    .byte $95, $9d, $ad, $89, $b2  ; "にほんご"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 13 + 11
    .byte 4
    .byte $83, $81, $89, $b2  ; "えいご"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 16 + 11
    .byte 12
    .byte $bd, "-", $25, $b2, $8f, $b2, $88, " ", $83, $81, $89, $b2  ; "コードだけ えいご"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 18 + 12
    .byte 3
    .byte $a9, $81, ":"  ; "れい:"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 23 + 12
    .byte 7
    .byte "A", ":", " ", $88, $ae, $92, $81  ; "A: けってい"
    d_xfer_terminator
.ENDPROC
.ASSERT .sizeof(DataC_Title_SettingsText_sXfer_arr) <= $100, error

;;; The bLang value for each language choice.
.PROC DataC_Title_SettingsLang_bLang_arr
    D_ARRAY .enum, eSetting
    d_byte Japanese, 0
    d_byte English,  bLang::WholeOriginal | bLang::CodeOriginal
    d_byte CodeOnly, bLang::CodeOriginal
    D_END
.ENDPROC

;;; The examples of instruction names: Japanese, then original.
.PROC DataC_Title_SettingsExamples_u8_arr8_arr
    .byte $a2, $8b, ' ', ' ', "IF  "  ; "もし"
    .byte $82, $89, $b2, $87, "MOVE"  ; "うごく"
    .byte $9e, $92, $b2, ' ', "TIL "  ; "まで"
    .byte $82, $91, $8c, ' ', "COPY"  ; "うつす"
    .byte $93, $9b, $b2, ' ', "GOTO"  ; "とぶ"
    .byte $93, $99, $b2, $8c, "SKIP"  ; "とばす"
    .byte $91, $85, $82, ' ', "ACT "  ; "つかう"
    .byte $a3, $8c, $a0, ' ', "REST"  ; "やすむ"
    .byte $80, $ab, $8d, $a8, "SYNC"  ; "あわせる"
    .byte $94, $a6, $8c, ' ', "BEEP"  ; "ならす"
    .byte $8f, $8c, ' ', ' ', "ADD "  ; "たす"
    .byte $9a, $87, ' ', ' ', "SUB "  ; "ひく"
    .byte $85, $88, $a8, ' ', "MUL "  ; "かける"
    .byte $84, $ab, $a7, ' ', "END "  ; "おわり"
.ENDPROC
kNumExamples = .sizeof(DataC_Title_SettingsExamples_u8_arr8_arr) / 8
.ASSERT kNumExamples * 8 <= $100, error

;;; Mode for the language settings screen.
;;; @prereq Rendering is disabled.
.EXPORT MainC_Title_Settings
.PROC MainC_Title_Settings
    jsr FuncC_Title_InitSettingsAndFadeIn
_GameLoop:
    jsr FuncC_Title_TickExample
    jsr FuncC_Title_DrawSettings
    jsr Func_ClearRestOfOamAndProcessFrame
    ;; Check A, B, and START buttons.
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::AButton | bJoypad::BButton | bJoypad::Start
    bne _Exit
    ;; Check Up button.
    ldx Zp_Settings_sState + sState::Current_eSetting
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::Up
    beq @noUp
    dex
    bpl _Select
    bmi _GameLoop  ; unconditional
    @noUp:
    ;; Check Down button.
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::Down
    beq _GameLoop
    inx
    cpx #eSetting::NUM_VALUES
    bge _GameLoop
_Select:
    stx Zp_Settings_sState + sState::Current_eSetting
    jsr Func_PlaySfxMenuMove
    jmp _GameLoop
_Exit:
    jsr Func_PlaySfxMenuConfirm
    jsr FuncC_Title_SaveLanguage
    jsr Func_FadeOutToBlack
    main_chr00_bank Ppu_ChrBgFontLower
    jmp MainC_Title_Menu
.ENDPROC

;;; Applies the current language choice, and saves it in SRAM.
.PROC FuncC_Title_SaveLanguage
    ldx Zp_Settings_sState + sState::Current_eSetting
    lda DataC_Title_SettingsLang_bLang_arr, x  ; param: bLang value
    pha  ; bLang value
    jsr FuncC_Title_SetLanguage
    pla  ; bLang value
    ora #kLangMagic
    ;; Enable writes to SRAM.
    ldy #bMmc3PrgRam::Enable
    sty Hw_Mmc3PrgRamProtect_wo
    sta Sram_Language_u8
    ;; Disable writes to SRAM.
    ldy #bMmc3PrgRam::Enable | bMmc3PrgRam::DenyWrites
    sty Hw_Mmc3PrgRamProtect_wo
    rts
.ENDPROC

;;; Initializes the settings screen, then fades it in.
;;; @prereq Rendering is disabled.
.PROC FuncC_Title_InitSettingsAndFadeIn
    jsr Func_Window_Disable
    jsr Func_ClearRestOfOam
    ;; Initialize state.
    lda #0
    sta Zp_Settings_sState + sState::ExampleIndex_u8
    lda #kExampleFrames
    sta Zp_Settings_sState + sState::ExampleTimer_u8
    ;; Start at the current language.
    ldx #eSetting::English
    bit Zp_LangWhole_u8
    bmi @setCurrent
    ldx #eSetting::CodeOnly
    bit Zp_LangCode_u8
    bmi @setCurrent
    ldx #eSetting::Japanese
    @setCurrent:
    stx Zp_Settings_sState + sState::Current_eSetting
    ;; Draw the screen.
    ldxy #Ppu_Nametable0_sName  ; param: nametable addr
    jsr FuncC_Title_ClearNametableTiles
    ldy #$00  ; param: attribute byte
    jsr Func_FillUpperAttributeTable
    ldax #DataC_Title_SettingsText_sXfer_arr  ; param: data pointer
    jsr Func_DirectPpuTransfer
    ;; Set CHR banks (the settings screen always has kana).
    lda #<.bank(Ppu_ChrBgFontUpperJa)
    sta Zp_Chr04Bank_u8
    main_chr00_bank Ppu_ChrBgFontLowerJa
    main_chr08_bank Ppu_ChrBgFontKana
    ;; Fade in.
    jsr FuncC_Title_DrawSettings
    jsr Func_ClearRestOfOam
    lda #bPpuMask::BgMain
    sta Zp_Render_bPpuMask
    lda #0
    sta Zp_PpuScrollX_u8
    sta Zp_PpuScrollY_u8
    jmp Func_FadeInFromBlackToNormal
.ENDPROC

;;; Switches to the next example instruction name when it's time.
.PROC FuncC_Title_TickExample
    dec Zp_Settings_sState + sState::ExampleTimer_u8
    bne @done
    lda #kExampleFrames
    sta Zp_Settings_sState + sState::ExampleTimer_u8
    ldx Zp_Settings_sState + sState::ExampleIndex_u8
    inx
    cpx #kNumExamples
    blt @setIndex
    ldx #0
    @setIndex:
    stx Zp_Settings_sState + sState::ExampleIndex_u8
    @done:
    rts
.ENDPROC

;;; Buffers a PPU transfer to draw the current example instruction name.
.PROC FuncC_Title_TransferExample
    lda Zp_PpuTransferLen_u8
    pha  ; start of PPU transfer entries
    ldax #_Template_sXfer_arr  ; param: data pointer
    jsr Func_BufferPpuTransfer
    pla  ; start of PPU transfer entries
    tax
    lda Zp_Settings_sState + sState::ExampleIndex_u8
    mul #8
    tay  ; index into DataC_Title_SettingsExamples_u8_arr8_arr
    lda #kExampleNameLength
    sta T0  ; num tiles left
    @loop:
    lda DataC_Title_SettingsExamples_u8_arr8_arr, y
    sta Ram_PpuTransfer_arr + 4, x
    lda DataC_Title_SettingsExamples_u8_arr8_arr + kExampleNameLength, y
    sta Ram_PpuTransfer_arr + 4 + kExampleOriginalCol - kExampleJapaneseCol, x
    inx
    iny
    dec T0  ; num tiles left
    bne @loop
    rts
_Template_sXfer_arr:
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kExampleRow + kExampleJapaneseCol
    .linecont -
    .byte kExampleTotalLength
    .assert kExampleArrowCol - kExampleJapaneseCol = 5, error
    .byte "     ", kTileIdBgArrowRight, "     "
    d_xfer_terminator
.ENDPROC

;;; Draws the arrow that points at the current choice, and the example.
.PROC FuncC_Title_DrawSettings
    ldax #_Arrows_sXfer_arr  ; param: data pointer
    ldy Zp_Settings_sState + sState::Current_eSetting
    beq @transfer
    ldax #_Arrows_sXfer_arr + kArrowsSize
    dey
    beq @transfer
    ldax #_Arrows_sXfer_arr + kArrowsSize * 2
    @transfer:
    jsr Func_BufferPpuTransfer
    jmp FuncC_Title_TransferExample
    .linecont +
_kArrowStart = Ppu_Nametable0_sName + kScreenWidthTiles * kSettingsFirstRow \
    + kSettingsArrowCol
    .linecont -
_Arrows_sXfer_arr:
    .linecont +
    .repeat eSetting::NUM_VALUES, current
    .repeat eSetting::NUM_VALUES, item
    d_xfer_header kPpuCtrlFlagsHorz, _kArrowStart + \
        kScreenWidthTiles * kSettingsRowStride * item
    .byte 1
    .if current = item
    .byte kTileIdBgArrowRight
    .else
    .byte ' '
    .endif
    .endrepeat
    d_xfer_terminator
    .endrepeat
kArrowsSize = 5 * eSetting::NUM_VALUES + 1
.ASSERT * - _Arrows_sXfer_arr = kArrowsSize * eSetting::NUM_VALUES, error
.ENDPROC

;;;=========================================================================;;;
