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

;;; The maximum number of devices that can exist at once in a room.
kMaxDevices = 8

;;; The OBJ tile IDs used for various device objects.
kConsoleScreenTileIdOk  = $1e
kConsoleScreenTileIdErr = $1f
kLeverHandleTileIdDown  = $20
kLeverHandleTileIdUp    = $21

;;;=========================================================================;;;

;;; Types of devices in a room that the player can interact with while standing
;;; in front.
.ENUM eDevice
    None
    Console
    Lever
    Sign
.ENDENUM

;;;=========================================================================;;;

;;; Static information about a given device.
.STRUCT sDevice
    ;; The type of this device.
    Type_eDevice .byte
    ;; The room block row for this device.
    BlockRow_u8  .byte
    ;; The room block column for this device.
    BlockCol_u8  .byte
    ;; The "target" for this device, whose meaning depends on the device type:
    ;;   * For consoles, this is the machine index.
    ;;   * For levers, this is the byte offset into Ram_MachineState for the
    ;;     lever's state value (0 or 1).
    ;;   * For signs, this is the dialog index.
    Target_u8    .byte
.ENDSTRUCT

;;;=========================================================================;;;
