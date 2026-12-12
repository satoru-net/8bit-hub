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

.INCLUDE "audio.inc"
.INCLUDE "charmap.inc"
.INCLUDE "macros.inc"
.INCLUDE "mmc3.inc"
.INCLUDE "newgame.inc"
.INCLUDE "ppu.inc"

.IMPORT Ppu_ChrBgFontKana
.IMPORT DataA_Pcm0_Well_arr
.IMPORT DataA_Pcm1_MaybeThisTime_arr
.IMPORT DataA_Pcm2_WillBeDifferent_arr
.IMPORT FuncC_Title_ClearNametableTiles
.IMPORT Func_ClearRestOfOam
.IMPORT Func_DirectPpuTransfer
.IMPORT Func_FadeInFromBlackToNormal
.IMPORT Func_FillUpperAttributeTable
.IMPORT Func_PlayPrgaPcm
.IMPORT Func_ProcessFrame
.IMPORT Func_WaitXFrames
.IMPORT Func_Window_Disable
.IMPORT MainC_Title_BeginGame
.IMPORTZP Zp_LangWhole_u8
.IMPORTZP Zp_Next_sAudioCtrl
.IMPORTZP Zp_PpuScrollX_u8
.IMPORTZP Zp_PpuScrollY_u8
.IMPORTZP Zp_Render_bPpuMask

;;;=========================================================================;;;

.SEGMENT "PRGC_Title"

;;; The PPU transfer entry for drawing the prologue text.
.PROC DataC_Title_PrologueText_sXfer_arr
    ;; (Japanese version) The English lines (as in the original), each
    ;; followed by the Japanese line.
    d_xfer_text_row 9, "Well..."
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 10 + (kScreenWidthTiles - 5) / 2
    .byte 5
    .byte $8a, $92, ".", ".", "."
    d_xfer_text_row 13, "Maybe this time"
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 14 + (kScreenWidthTiles - 6) / 2
    .byte 6
    .byte $89, $ad, $93, $b2, $89, $8e
    d_xfer_text_row 17, "will be different."
    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * 18 + (kScreenWidthTiles - 13) / 2
    .byte 13
    .byte $90, $85, $b2, $82, " ", $85, $a2, " ", $8b, $a9, $94, $81, "."
    d_xfer_terminator
.ENDPROC

;;; (Settings version) The same, in the original English only.
.PROC DataC_Title_PrologueTextEn_sXfer_arr
    d_xfer_text_row 12, "Well..."
    d_xfer_text_row 14, "Maybe this time"
    d_xfer_text_row 16, "will be different."
    d_xfer_terminator
.ENDPROC

;;; Mode for running the story prologue when a new game is started.
;;; @prereq Rendering is disabled.
;;; @prereq No saved game exists.
.EXPORT MainC_Title_Prologue
.PROC MainC_Title_Prologue
    jsr Func_Window_Disable
    jsr Func_ClearRestOfOam
    ;; Disable audio.
    lda #0
    sta Zp_Next_sAudioCtrl + sAudioCtrl::Next_bAudio
    jsr Func_ProcessFrame
    ;; Clear the upper nametable.
    ldxy #Ppu_Nametable0_sName  ; param: nametable addr
    jsr FuncC_Title_ClearNametableTiles
    ldy #$00  ; param: attribute byte
    jsr Func_FillUpperAttributeTable
    ;; (Japanese version) Use the kana tiles for the prologue text.
    main_chr08_bank Ppu_ChrBgFontKana
    ;; Draw the prologue text.
    ldax #DataC_Title_PrologueText_sXfer_arr  ; param: data pointer
    bit Zp_LangWhole_u8
    bpl @transfer
    ldax #DataC_Title_PrologueTextEn_sXfer_arr  ; param: data pointer
    @transfer:
    jsr Func_DirectPpuTransfer
    ;; Fade in the screen.
    lda #bPpuMask::BgMain | bPpuMask::ObjMain
    sta Zp_Render_bPpuMask
    lda #0
    sta Zp_PpuScrollX_u8
    sta Zp_PpuScrollY_u8
    jsr Func_FadeInFromBlackToNormal
    ldx #10  ; param: num frames
    jsr Func_WaitXFrames
    ;; Play the prologue PCM data.
    main_prga_bank DataA_Pcm0_Well_arr
    jsr Func_PlayPrgaPcm
    main_prga_bank DataA_Pcm1_MaybeThisTime_arr
    jsr Func_PlayPrgaPcm
    main_prga_bank DataA_Pcm2_WillBeDifferent_arr
    jsr Func_PlayPrgaPcm
    ldx #60  ; param: num frames
    jsr Func_WaitXFrames
    ;; Start a new game.
    lda #eNewGame::Town  ; param: eNewGame value
    jmp MainC_Title_BeginGame
.ENDPROC

;;;=========================================================================;;;
