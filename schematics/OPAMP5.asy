Version 4
; Copyright (C) 2026 Diptopal Basu <embeddedfreedom>
;
; This program is free software: you can redistribute it and/or modify
; it under the terms of the GNU General Public License as published by
; the Free Software Foundation, either version 3 of the License, or
; (at your option) any later version.
;
; This program is distributed in the hope that it will be useful,
; but WITHOUT ANY WARRANTY; without even the implied warranty of
; MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
; GNU General Public License for more details.
;
; You should have received a copy of the GNU General Public License
; along with this program.  If not, see <https://www.gnu.org/licenses/>.
;
SymbolType CELL
LINE Normal -24 28 -24 100
LINE Normal -24 28 24 64
LINE Normal -24 100 24 64
LINE Normal 24 64 32 64
LINE Normal -32 48 -24 48
LINE Normal -32 80 -24 80
LINE Normal -19 48 -11 48
LINE Normal -19 80 -11 80
LINE Normal -15 76 -15 84
LINE Normal 0 32 0 46
LINE Normal 0 96 0 82
LINE Normal -3 53 3 53
LINE Normal 0 50 0 56
LINE Normal -3 75 3 75
WINDOW 0 16 32 Left 2
WINDOW 3 16 112 Left 2
SYMATTR Value OPAMP5
SYMATTR Prefix X
SYMATTR Description Op-amp with supply pins, for a subcircuit model named in Value
PIN -32 80 NONE 8
PINATTR PinName In+
PINATTR SpiceOrder 1
PIN -32 48 NONE 8
PINATTR PinName In-
PINATTR SpiceOrder 2
PIN 0 32 NONE 8
PINATTR PinName V+
PINATTR SpiceOrder 4
PIN 0 96 NONE 8
PINATTR PinName V-
PINATTR SpiceOrder 5
PIN 32 64 NONE 8
PINATTR PinName OUT
PINATTR SpiceOrder 3
