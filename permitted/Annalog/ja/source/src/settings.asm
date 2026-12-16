;;;=========================================================================;;;
;;; (Settings version) The language settings screen.                           ;;;
;;; Annalog is Copyright 2022 Matthew D. Steele, GNU GPL v3 or later.         ;;;
;;;=========================================================================;;;

.INCLUDE "charmap.inc"
.INCLUDE "cpu.inc"
.INCLUDE "cursor.inc"
.INCLUDE "joypad.inc"
.INCLUDE "lang.inc"
.INCLUDE "macros.inc"
.INCLUDE "mmc3.inc"
.INCLUDE "oam.inc"
.INCLUDE "ppu.inc"
.INCLUDE "window.inc"

.IMPORT FuncC_Title_ClearNametableTiles
.IMPORT Func_AllocOneObject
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
.IMPORT Ppu_ChrObjAnnaNormal
.IMPORT Ram_Oam_sObj_arr64
.IMPORT Sram_Language_u8
.IMPORTZP Zp_Chr04Bank_u8
.IMPORTZP Zp_EasyRules_u8
.IMPORTZP Zp_LangCode_u8
.IMPORTZP Zp_LangWhole_u8
.IMPORTZP Zp_P1ButtonsPressed_bJoypad
.IMPORTZP Zp_PpuScrollX_u8
.IMPORTZP Zp_PpuScrollY_u8
.IMPORTZP Zp_Render_bPpuMask
.IMPORTZP Zp_RoomState

;;;=========================================================================;;;

;;; The items (rows) on the settings screen.
.ENUM eSetting
    Whole
    Code
    Easy
    Back
    NUM_VALUES
.ENDENUM

;;; The nametable tile rows for the items.
kSettingsWholeRow = 7
kSettingsCodeRow  = 10
kSettingsEasyRow  = 22
kSettingsBackRow  = 25

;;; The nametable tile column for the arrow that points at the current item.
kSettingsArrowCol = 2

;;; The screen X-positions and widths (in tiles) of the two choices.
kSettingsJapaneseObjX  = 16 * kTileWidthPx
kSettingsJapaneseWidth = 5  ; "にほんご"
kSettingsOriginalObjX  = 24 * kTileWidthPx
kSettingsOriginalWidth = 4  ; "えいご"
kSettingsEnglishWidth  = 3  ; "JPN" or "ENG"

;;; The nametable tile row and column for the top-left corner of the table of
;;; instruction names (just below the item for the instruction names), its width
;;; in tiles, and its number of rows of names.  It looks like the opcode menu in
;;; the console window: the same borders, and the same two columns of names.
kTableTopRow  = kSettingsCodeRow + 2
kTableLeftCol = 15
.DEFINE kTableWidth 11
.DEFINE kTableNameRows 7

;;; State data for the settings screen.
.STRUCT sState
    Current_eSetting .byte
    ;; The bLang value that is being edited.
    Lang_bLang       .byte
    ;; The Zp_LangWhole_u8 and Zp_LangCode_u8 values that the text and the table
    ;; of instruction names on the screen were drawn for.
    TextLang_u8      .byte
    TableLang_u8     .byte
.ENDSTRUCT
Zp_Settings_sState := Zp_RoomState

;;;=========================================================================;;;

;;; Emits a PPU transfer entry that draws or erases the arrow for one item.
.MACRO _Arrow current, item, row
    .local addr
addr = Ppu_Nametable0_sName + kScreenWidthTiles * row + kSettingsArrowCol
    d_xfer_header kPpuCtrlFlagsHorz, addr
    .byte 1
    .if current = item
    .byte kTileIdBgArrowRight
    .else
    .byte ' '
    .endif
.ENDMACRO

;;;=========================================================================;;;

.SEGMENT "PRG8"

;;; The PPU transfer entries for the names in the table, in the original English.
.PROC Data_SettingsNamesEn_sXfer_arr
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 1) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "BEEP END "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 2) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "REST MUL "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 3) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "SYNC SUB "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 4) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "COPY ADD "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 5) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "SKIP TIL "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 6) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "GOTO IF  "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 7) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte "MOVE ACT "
    d_xfer_terminator
.ENDPROC

;;;=========================================================================;;;

.SEGMENT "PRGC_Title"

;;; Sets Zp_LangWhole_u8 and Zp_LangCode_u8 from Sram_Language_u8.
;;; @thread RESET
.EXPORT FuncC_Title_LoadLanguage
.PROC FuncC_Title_LoadLanguage
    lda Sram_Language_u8
    and #kLangMagicMask
    cmp #kLangMagic
    beq @valid
    cmp #kPrevLangMagic
    beq @prevVersion
    cmp #kOldLangMagic
    beq @oldVersion
    lda #bLang::EasyRules  ; all Japanese, easy rules
    bne FuncC_Title_SetLanguage  ; unconditional
    @prevVersion:
    lda Sram_Language_u8
    and #bLang::WholeOriginal | bLang::CodeOriginal
    ora #bLang::EasyRules
    bne FuncC_Title_SetLanguage  ; unconditional
    @oldVersion:
    lda Sram_Language_u8
    and #bLang::WholeOriginal
    beq @oldJapanese
    lda #bLang::WholeOriginal | bLang::CodeOriginal | bLang::EasyRules
    bne FuncC_Title_SetLanguage  ; unconditional
    @oldJapanese:
    lda Sram_Language_u8
    and #bLang::CodeOriginal  ; (bit 2 is part of the old magic number)
    ora #bLang::EasyRules
    bne FuncC_Title_SetLanguage  ; unconditional
    @valid:
    lda Sram_Language_u8
    and #<~kLangMagicMask  ; param: bLang value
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
    tay
    lda #0
    ror a
    sta Zp_LangCode_u8
    .assert bLang::EasyRules = 4, error
    tya
    lsr a  ; now C is EasyRules
    lda #0
    ror a
    sta Zp_EasyRules_u8
    rts
.ENDPROC

;;; The PPU transfer entries for the text on the settings screen, in Japanese and
;;; in English.  Both write exactly the same tiles, so that either can replace
;;; the other, and both are small enough to buffer along with the arrows.
.PROC DataC_Title_SettingsTextJa_sXfer_arr
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 2 + 12
    .byte 8
    .byte " ", " ", $8d, $ae, $92, $81, " ", " "  ; "  せってい"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 4 + 10
    .byte 12
    .byte "-", $88, $b2, $ad, $89, $b2, " ", $8d, $ae, $92, $81, "-"  ; "ーげんご せっていー"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kSettingsWholeRow + 4
    .linecont -
    .byte 24
    .byte $31, $27, $40, "-", $a3, " ", $85, $81, $ab, " ", " ", " "  ; "メニューや かいわ"
    .byte $95, $9d, $ad, $89, $b2, " ", " ", " ", $83, $81, $89, $b2  ; "にほんご   えいご"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kSettingsCodeRow + 4
    .linecont -
    .byte 24
    .byte $86, $85, $81, $98, " ", $a1, $81, $a9, $81, " ", " ", " "  ; "きかいの めいれい"
    .byte $95, $9d, $ad, $89, $b2, " ", " ", " ", $83, $81, $89, $b2  ; "にほんご   えいご"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kSettingsEasyRow + 4
    .linecont -
    .byte 24
    .byte $86, $85, $81, $98, " ", $86, $9e, $a7, " ", " ", " ", " "  ; "きかいの きまり"
    .byte " ", $9b, $91, $82, " ", " ", " ", " ", $a3, $8a, $8b, $81  ; " ふつう    やさしい"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * kSettingsBackRow + 4
    .byte 4
    .byte $a2, $93, $b2, $a8  ; "もどる"
    d_xfer_terminator
.ENDPROC
.PROC DataC_Title_SettingsTextEn_sXfer_arr
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 2 + 12
    .byte 8
    .byte "SETTINGS"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 4 + 10
    .byte 12
    .byte " -Language- "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kSettingsWholeRow + 4
    .linecont -
    .byte 24
    .byte "Menu,Talk   "
    .byte "JPN     ENG "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kSettingsCodeRow + 4
    .linecont -
    .byte 24
    .byte "ProgramCode "
    .byte "JPN     ENG "
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * kSettingsEasyRow + 4
    .linecont -
    .byte 24
    .byte "Easy Rules  "
    .byte "OFF     ON  "
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * kSettingsBackRow + 4
    .byte 4
    .byte "Back"
    d_xfer_terminator
.ENDPROC
;;; The text is never buffered in the same frame as the arrows.
.ASSERT .sizeof(DataC_Title_SettingsTextJa_sXfer_arr) <= $80, error
.ASSERT .sizeof(DataC_Title_SettingsTextEn_sXfer_arr) <= $80, error

;;; The PPU transfer entries for the borders of the table of instruction
;;; names.
.PROC DataC_Title_SettingsTable_sXfer_arr
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow) + kTableLeftCol
    .linecont -
    .byte kTableWidth
    .byte kTileIdBgWindowTopLeft
    .repeat kTableWidth - 2
    .byte kTileIdBgWindowHorz
    .endrepeat
    .byte kTileIdBgWindowTopRight
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + kTableNameRows + 1) + kTableLeftCol
    .linecont -
    .byte kTableWidth
    .byte kTileIdBgWindowBottomLeft
    .repeat kTableWidth - 2
    .byte kTileIdBgWindowHorz
    .endrepeat
    .byte kTileIdBgWindowBottomRight
    .linecont +
    d_xfer_header kPpuCtrlFlagsVert, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 1) + kTableLeftCol
    .linecont -
    .byte kTableNameRows
    .repeat kTableNameRows
    .byte kTileIdBgWindowVert
    .endrepeat
    .linecont +
    d_xfer_header kPpuCtrlFlagsVert, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 1) + kTableLeftCol + kTableWidth - 1
    .linecont -
    .byte kTableNameRows
    .repeat kTableNameRows
    .byte kTileIdBgWindowVert
    .endrepeat
    d_xfer_terminator
.ENDPROC

;;; The PPU transfer entries for the names in the table, in Japanese.
.PROC DataC_Title_SettingsNamesJa_sXfer_arr
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 1) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $94, $a6, $8c, ' ', " ", $84, $ab, $a7, ' '  ; "ならす", "おわり"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 2) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $a3, $8c, $a0, ' ', " ", $85, $88, $a8, ' '  ; "やすむ", "かける"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 3) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $80, $ab, $8d, $a8, " ", $9a, $87, ' ', ' '  ; "あわせる", "ひく"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 4) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $82, $91, $8c, ' ', " ", $8f, $8c, ' ', ' '  ; "うつす", "たす"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 5) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $93, $99, $b2, $8c, " ", $9e, $92, $b2, ' '  ; "とばす", "まで"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 6) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $93, $9b, $b2, ' ', " ", $a2, $8b, ' ', ' '  ; "とぶ", "もし"
    .linecont +
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + \
        kScreenWidthTiles * (kTableTopRow + 7) + kTableLeftCol + 1
    .linecont -
    .byte kTableWidth - 2
    .byte $82, $89, $b2, $87, " ", $91, $85, $82, ' '  ; "うごく", "つかう"
    d_xfer_terminator
.ENDPROC

;;; Mode for the language settings screen.
;;; @prereq Rendering is disabled.
.EXPORT MainC_Title_Settings
.PROC MainC_Title_Settings
    jsr FuncC_Title_InitSettingsAndFadeIn
_GameLoop:
    jsr FuncC_Title_DrawSettings
    jsr Func_ClearRestOfOamAndProcessFrame
    ;; Check B button and START button.
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::BButton | bJoypad::Start
    bne _Exit
    ;; Check Up button.
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::Up
    beq @noUp
    lda Zp_Settings_sState + sState::Current_eSetting
    beq @noUp
    dec Zp_Settings_sState + sState::Current_eSetting
    jsr Func_PlaySfxMenuMove
    @noUp:
    ;; Check Down button.
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::Down
    beq @noDown
    lda Zp_Settings_sState + sState::Current_eSetting
    cmp #eSetting::NUM_VALUES - 1
    bge @noDown
    inc Zp_Settings_sState + sState::Current_eSetting
    jsr Func_PlaySfxMenuMove
    @noDown:
    ;; Check A button (toggle, or go back) and Left/Right buttons (choose).
    lda Zp_Settings_sState + sState::Current_eSetting
    cmp #eSetting::Back
    beq @onBack
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::AButton | bJoypad::Left | bJoypad::Right
    beq _GameLoop
    jsr FuncC_Title_ChangeSetting
    jmp _GameLoop
    @onBack:
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::AButton
    beq _GameLoop
_Exit:
    jsr Func_PlaySfxMenuConfirm
    jsr FuncC_Title_SaveLanguage
    jsr Func_FadeOutToBlack
    main_chr00_bank Ppu_ChrBgFontLower
    jmp MainC_Title_Menu
.ENDPROC

;;; Saves the language settings in SRAM.
.PROC FuncC_Title_SaveLanguage
    lda Zp_Settings_sState + sState::Lang_bLang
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

;;; Changes the current setting, depending on which buttons are pressed.
;;; @prereq The current eSetting is not Back.
.PROC FuncC_Title_ChangeSetting
    ldx Zp_Settings_sState + sState::Current_eSetting
    lda Zp_Settings_sState + sState::Lang_bLang
    sta T0  ; old bLang value
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::Left
    bne @japanese
    lda Zp_P1ButtonsPressed_bJoypad
    and #bJoypad::Right
    bne @original
    @toggle:
    lda T0  ; old bLang value
    eor _Bit_bLang_arr, x
    jmp @set
    @japanese:
    lda _Bit_bLang_arr, x
    eor #$ff
    and T0  ; old bLang value
    jmp @set
    @original:
    lda T0  ; old bLang value
    ora _Bit_bLang_arr, x
    @set:
    cmp T0  ; old bLang value
    beq @done  ; no change
    sta Zp_Settings_sState + sState::Lang_bLang
    jsr FuncC_Title_SetLanguage
    jmp Func_PlaySfxMenuConfirm
    @done:
    rts
_Bit_bLang_arr:
    D_ARRAY .enum, eSetting, 1
    d_byte Whole, bLang::WholeOriginal
    d_byte Code,  bLang::CodeOriginal
    d_byte Easy,  bLang::EasyRules
    d_byte Back,  0
    D_END
.ENDPROC

;;; Initializes the settings screen, then fades it in.
;;; @prereq Rendering is disabled.
.PROC FuncC_Title_InitSettingsAndFadeIn
    jsr Func_Window_Disable
    jsr Func_ClearRestOfOam
    ;; Initialize state.
    lda #eSetting::Whole
    sta Zp_Settings_sState + sState::Current_eSetting
    .assert eSetting::Whole = 0, error
    lda #0
    bit Zp_LangWhole_u8
    bpl @wholeJapanese
    ora #bLang::WholeOriginal
    @wholeJapanese:
    bit Zp_LangCode_u8
    bpl @codeJapanese
    ora #bLang::CodeOriginal
    @codeJapanese:
    bit Zp_EasyRules_u8
    bpl @normalRules
    ora #bLang::EasyRules
    @normalRules:
    sta Zp_Settings_sState + sState::Lang_bLang
    ;; Draw the screen.
    ldxy #Ppu_Nametable0_sName  ; param: nametable addr
    jsr FuncC_Title_ClearNametableTiles
    ldy #$00  ; param: attribute byte
    jsr Func_FillUpperAttributeTable
    jsr FuncC_Title_GetSettingsText  ; returns AX
    jsr Func_DirectPpuTransfer
    jsr FuncC_Title_GetSettingsNames  ; returns AX
    jsr Func_DirectPpuTransfer
    ldax #DataC_Title_SettingsTable_sXfer_arr  ; param: data pointer
    jsr Func_DirectPpuTransfer
    ;; Set CHR banks.  FuncC_Title_GetSettingsText has already set the ones for
    ;; the letters and the katakana.  The hiragana are always available.
    main_chr08_bank Ppu_ChrBgFontKana
    main_chr10_bank Ppu_ChrObjAnnaNormal  ; for the cursor tiles
    ;; Fade in.
    jsr FuncC_Title_DrawSettings
    jsr Func_ClearRestOfOam
    lda #bPpuMask::BgMain | bPpuMask::ObjMain
    sta Zp_Render_bPpuMask
    lda #0
    sta Zp_PpuScrollX_u8
    sta Zp_PpuScrollY_u8
    jmp Func_FadeInFromBlackToNormal
.ENDPROC

;;; Returns the text for the current language, and sets the CHR banks for it.  The
;;; banks take effect in the next NMI, along with any buffered PPU transfers.
;;; @return AX The PPU transfer entries for the text.
.PROC FuncC_Title_GetSettingsText
    lda #<.bank(Ppu_ChrBgFontUpperJa)
    ora Zp_LangWhole_u8  ; original tiles are at bank + $80
    sta Zp_Chr04Bank_u8
    lda #<.bank(Ppu_ChrBgFontLowerJa)
    ora Zp_LangWhole_u8
    sta Zp_Chr00Bank_u8
    ldy Zp_LangWhole_u8
    sty Zp_Settings_sState + sState::TextLang_u8
    bmi @original
    ldax #DataC_Title_SettingsTextJa_sXfer_arr
    rts
    @original:
    ldax #DataC_Title_SettingsTextEn_sXfer_arr
    rts
.ENDPROC

;;; Returns the names for the table of instruction names.
;;; @return AX The PPU transfer entries for the names.
.PROC FuncC_Title_GetSettingsNames
    ldy Zp_LangCode_u8
    sty Zp_Settings_sState + sState::TableLang_u8
    bmi @original
    ldax #DataC_Title_SettingsNamesJa_sXfer_arr
    rts
    @original:
    ldax #Data_SettingsNamesEn_sXfer_arr
    rts
.ENDPROC

;;; Buffers a PPU transfer to redraw the text or the table of instruction names,
;;; if its setting has changed since it was last drawn, or else one to draw the
;;; arrow that points at the current item.  Only one of these is done per frame,
;;; so this never overfills the buffer.
.PROC FuncC_Title_RedrawSettingsText
    lda Zp_LangWhole_u8
    cmp Zp_Settings_sState + sState::TextLang_u8
    beq @textDone
    jsr FuncC_Title_GetSettingsText  ; returns AX
    jmp Func_BufferPpuTransfer
    @textDone:
    lda Zp_LangCode_u8
    cmp Zp_Settings_sState + sState::TableLang_u8
    beq @drawArrow
    jsr FuncC_Title_GetSettingsNames  ; returns AX
    jmp Func_BufferPpuTransfer
    @drawArrow:
    ldy Zp_Settings_sState + sState::Current_eSetting
    lda _Arrows_sXfer_arr_ptr_1_arr, y
    ldx _Arrows_sXfer_arr_ptr_0_arr, y
    jmp Func_BufferPpuTransfer
.REPEAT 2, table
    D_TABLE_LO table, _Arrows_sXfer_arr_ptr_0_arr
    D_TABLE_HI table, _Arrows_sXfer_arr_ptr_1_arr
    D_TABLE .enum, eSetting
    d_entry table, Whole, (_Arrows_sXfer_arr + kArrowsSize * 0)
    d_entry table, Code,  (_Arrows_sXfer_arr + kArrowsSize * 1)
    d_entry table, Easy,  (_Arrows_sXfer_arr + kArrowsSize * 2)
    d_entry table, Back,  (_Arrows_sXfer_arr + kArrowsSize * 3)
    D_END
.ENDREPEAT
_Arrows_sXfer_arr:
    .repeat eSetting::NUM_VALUES, current
    _Arrow current, eSetting::Whole, kSettingsWholeRow
    _Arrow current, eSetting::Code,  kSettingsCodeRow
    _Arrow current, eSetting::Easy,  kSettingsEasyRow
    _Arrow current, eSetting::Back,  kSettingsBackRow
    d_xfer_terminator
    .endrepeat
kArrowsSize = 5 * eSetting::NUM_VALUES + 1
.ASSERT * - _Arrows_sXfer_arr = kArrowsSize * eSetting::NUM_VALUES, error
.ENDPROC

;;; Draws the arrow that points at the current item, the bars behind the current
;;; choices, and any text that needs to be redrawn.
.PROC FuncC_Title_DrawSettings
    jsr FuncC_Title_RedrawSettingsText
_DrawBars:
    lda #kSettingsWholeRow * kTileHeightPx - 1  ; param: Y-position
    ldy Zp_LangWhole_u8  ; param: $00 for Japanese, $80 for original
    jsr _DrawBar
    lda #kSettingsCodeRow * kTileHeightPx - 1
    ldy Zp_LangCode_u8  ; param: $00 for Japanese, $80 for original
    jsr _DrawBar
    lda #kSettingsEasyRow * kTileHeightPx - 1
    ldy Zp_EasyRules_u8  ; param: $00 for normal, $80 for easy
_DrawBar:
    sta T0  ; Y-position
    lda #kSettingsJapaneseObjX
    ldx #kSettingsJapaneseWidth - 1
    cpy #0
    beq @setPos
    lda #kSettingsOriginalObjX
    ldx #kSettingsOriginalWidth - 1
    @setPos:
    sta T1  ; X-position
    bit Zp_LangWhole_u8
    bpl @setWidth
    ldx #kSettingsEnglishWidth - 1
    @setWidth:
    stx T2  ; width - 1
    @loop:
    jsr Func_AllocOneObject  ; preserves X and T0+, returns Y
    txa
    beq @side  ; right side
    cpx T2  ; width - 1
    beq @side  ; left side
    lda #kTileIdObjCursorSolidMiddle
    bne @setTileId  ; unconditional
    @side:
    lda #kTileIdObjCursorSolidLeft
    @setTileId:
    sta Ram_Oam_sObj_arr64 + sObj::Tile_u8, y
    lda #bObj::Pri | kPaletteObjCursor
    cpx #0
    bne @noFlip
    eor #bObj::FlipH
    @noFlip:
    sta Ram_Oam_sObj_arr64 + sObj::Flags_bObj, y
    lda T0  ; Y-position
    sta Ram_Oam_sObj_arr64 + sObj::YPos_u8, y
    lda T1  ; X-position
    sta Ram_Oam_sObj_arr64 + sObj::XPos_u8, y
    add #kTileWidthPx
    sta T1  ; X-position
    dex
    bpl @loop
    rts
.ENDPROC

;;;=========================================================================;;;
