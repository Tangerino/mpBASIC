# The mpBASIC language

A reference for people who write programs. For the Python side, see
[python-api.md](python-api.md); for the commands that reach hardware, see
[modules.md](modules.md).

- [A first program](#a-first-program)
- [Program text](#program-text)
- [Values and variables](#values-and-variables)
- [Arrays](#arrays)
- [Expressions](#expressions)
- [Statements](#statements)
- [Events: WHEN, AFTER and gates](#events-when-after-and-gates)
- [Words from the host](#words-from-the-host)
- [Unicode](#unicode)
- [Limits](#limits)
- [Errors](#errors)

## A first program

```basic
REM Count to three, twice a second
FOR I = 1 TO 3
    PRINT "tick ", I, "\n"
    WAIT 0.5
NEXT
PRINT "done\n"
```

Three things to know before anything else:

- **`PRINT` does not start a new line.** Write `"\n"` where you want one.
- **An `IF` whose line ends at `THEN` opens a block, closed by `ENDIF`.** One
  with a statement after `THEN` is complete on its line and has no `ENDIF`.
- A name without a prefix is a number, `$NAME` is a string and `@NAME` is a
  *gate*: a value that lives outside the program, in the device.

## Program text

A program is plain text, one statement per line. Lines may end with LF, CRLF
or CR. Upper and lower case are the same everywhere except inside strings:
`print`, `Print` and `PRINT` are one keyword, `total` and `TOTAL` one variable.

`REM` starts a comment that runs to the end of the line. It can follow a
statement:

```basic
REM Whole-line comment
LIMIT = 30 REM and one after a statement
```

A program runs in source order. Any line may start with an optional numeric
**label** for `GOTO` or `GOSUB`. A label may stand on its own. Targets are
matched by spelling, ignoring letter case. For example, `20` and `020` can
name different destinations, while `0xAF` and `0Xaf` name the same one.
Error messages count physical lines starting at one.

```basic
    GOSUB 100
    END
100 PRINT "in the subroutine\n"
    RETURN
```

Indentation is free. Statements may also follow one another on a line,
separated by spaces, which is mostly useful after `THEN`:
`WHEN @DOOR = 1 THEN GOSUB 200`.

## Values and variables

There are two kinds of value.

**Numbers.** Integers are exact up to 64 bits; a result that does not fit
becomes a floating point number. Floating point has the precision of the
MicroPython firmware: single precision (about 7 digits) on ESP32 boards.

```basic
A = 42
B = 3.14
C = 1.5e3          REM 1500
D = 1e-3           REM 0.001
E = 0xFF           REM 255, hexadecimal (up to 8 digits)
```

A number is written starting with a digit: `0.5`, not `.5`.

**Strings.** Text of up to 255 bytes, written between double quotes, on one
line. A literal in the program holds up to 127 bytes. Inside the quotes:

| Write | For |
|---|---|
| `\n` | new line |
| `\r` | carriage return |
| `\t` | tab |
| `\a` | bell |
| `\"` | a double quote |
| `\\` | a backslash |

Any other use of `\` is an error.

**Variables** are made by using them; there is nothing to declare.

| Written | Is | Starts as |
|---|---|---|
| `NAME` | a number | `0` |
| `$NAME` | a string | `""` |
| `@NAME` | a gate: a value the device provides | whatever the device says |

A name has up to 47 bytes, starts with a letter or `_`, and goes on to the next
space or operator. Keywords, and the words the host adds, cannot be names.

These strings are read-only and always current:

| Name | Value | Example |
|---|---|---|
| `$TIME` | the time | `13:05:09` |
| `$DATE` | the date, day first | `24/12/2026` |
| `$YEAR` `$MONTH` `$DAY` | parts of the date | `2026` `12` `24` |
| `$HOUR` `$MINUTE` `$SECOND` | parts of the time | `13` `05` `09` |

Two more names have a role: `RESULT` and `$RESULT` receive what a host word
returns when it is used as a statement (see [Words](#words-from-the-host)).

## Arrays

An array is a row of numbered values under one name. `DIM` makes it:

```basic
DIM READING(23)           REM 24 numbers: READING(0) to READING(23)
DIM $NAME(3), TOTAL(N)    REM several at once; the size may be an expression
```

The number in `DIM` is that of the **last** element, and the first is 0: `DIM
A(10)` suits those who count from 0 and those who count from 1. Number arrays
start filled with `0`, string arrays with `""`.

An element is used wherever a variable is:

```basic
DIM READING(23)
READING(HOUR) = @TEMP
IF READING(HOUR) > READING(0) THEN PRINT "warmer than at midnight\n"

FOR I = 0 TO UBOUND(READING)
    SUM = SUM + READING(I)
NEXT
PRINT "average ", SUM / (UBOUND(READING) + 1), "\n"
```

- The index is any numeric expression; a fraction is dropped. An index the
  array does not have stops the program with `Index out of range`.
- `UBOUND(A)` is the number of the last element of `A`.
- Statements that store into a variable store into an element just the same:
  `INPUT A(I)`, `POP $S(2)`, `STRCAT $S(I), "x"`, `SETBIT FLAGS(3), 0`. The
  two exceptions are the variable of a `FOR` and the target of `AFTER`, which
  are plain variables.
- An array has one dimension, and its name alone is not a value: `PRINT A` is
  an error.
- `DIM` of an array that exists makes it anew: the new size, every element
  empty.
- `A` and `$A` are different arrays. A name is an array or a plain variable,
  never both at once.
- The host may hand the program an array that is ready (a table of set
  points, a list of names). Such an array is used without `DIM`.

Arrays are the one thing in a program whose size its text does not fix, so the
host limits them: all the arrays of a program together have at most 1000
elements, unless the host chose another number.

## Expressions

Operators, from the one that binds least to the one that binds most:

| | Operators | Meaning |
|---|---|---|
| 1 | `OR` | 1 if either side is true |
| 2 | `AND` | 1 if both sides are true |
| 3 | `NOT` | 1 if what follows is false |
| 4 | `=` `<>` `<` `>` `<=` `>=` | comparison: 1 or 0 |
| 5 | `XOR` | bitwise exclusive or |
| 6 | <code>&#124;</code> | bitwise or |
| 7 | `&` | bitwise and |
| 8 | `<<` | shift left |
| 9 | `>>` | shift right |
| 10 | `MIN` | the smaller of two: `A MIN B` |
| 11 | `MAX` | the larger of two: `A MAX B` |
| 12 | `+` `-` | add, subtract; `+` also joins two strings |
| 13 | `*` `/` `%` | multiply, divide, remainder |
| 14 | `^` | power; `2^3^2` is `2^(3^2)` |
| 15 | `-` `+` `~` | sign, bitwise not |

Operators on the same row go left to right. Parentheses change the order, up
to 24 deep.

What is worth knowing:

- **True and false** are numbers: 0 is false, anything else is true, and
  comparisons give 1 or 0. `AND` and `OR` always evaluate both sides.
- `NOT` applies to a whole comparison: `NOT A = B` is `NOT (A = B)`.
- **`/` is real division**: `7 / 2` is `3.5`. Use `FLOOR(7 / 2)` for `3`.
- **Dividing by zero is an error** and stops the program, with `/` and with
  `%`. Where the divisor may be zero, test it in an `IF` of its own:
  `IF N <> 0 THEN AVERAGE = SUM / N`. An `AND` in the same condition would not
  protect the division, as both of its sides are evaluated.
- `%` is the remainder of a division of integers: a fraction is dropped from
  both sides first, and the result has the sign of the left side, so
  `-7 % 2` is `-1`. The numbers may be as big as integers get.
- The bit operators (`XOR` `|` `&` `<<` `>>` `~`) work on 32-bit signed
  integers: a fraction is dropped first, and of a bigger number the low 32
  bits are what is used. A shift by 32 places or more leaves none of the
  bits: `1 << 32` is `0`.
- `^` gives an integer for an integer raised to 0..63, as long as the result
  fits 64 bits; anything else is floating point. A negative number raised to
  a power that is not whole, `-8 ^ 0.5`, has no result among these numbers
  and is an error. Zero raised to a negative power, `0 ^ -1`, is a division
  by zero, and is the same error as one.
- A sign binds tighter than `^`: `-2 ^ 2` is `4`.
- `MIN` and `MAX` bind less than `+`: `2 + 3 MAX 4` is `5`.
- Strings compare with strings: `=` `<>` `<` `>` `<=` `>=`. A string is never
  equal to a number, and asking which of the two is larger is an error.
- Arithmetic on a string is an error (`"Number expected"`): convert with
  `VAL` first.

Functions take their argument in parentheses:

| Function | Value |
|---|---|
| `ABS(x)` | absolute value |
| `SQRT(x)` | square root |
| `SIN(x)` `COS(x)` | sine and cosine, `x` in radians |
| `LOG(x)` | logarithm, base 10 |
| `LN(x)` | natural logarithm |
| `FLOOR(x)` | the largest integer not above `x` |
| `UBOUND(A)` | the number of the last element of the [array](#arrays) `A` |
| `YEAR` `MONTH` `DAY` | the date, as numbers |
| `HOUR` `MINUTE` `SECOND` | the time, as numbers |
| `CLOCK` | milliseconds since the program was loaded, for measuring intervals: `T = CLOCK` ... `CLOCK - T`. It only goes up, for as long as the device stays on |

The last three rows take no argument. A function the mathematics does not
allow, such as `SQRT(-1)`, stops the program with an error.

## Statements

### Assignment

```basic
COUNT = COUNT + 1
$NAME = "pump " + $ID
@VALVE = 1
```

A string variable takes a *list*, as `PRINT` does, so numbers and text mix
freely:

```basic
$MSG = "level "; LEVEL; " of "; MAXIMUM
```

A number given to a string variable becomes its text; text given to a number
variable is an error.

### PRINT

```basic
PRINT "Temperature: ", T, " C\n"
```

Prints a list of expressions, separated by `,` or `;` (they mean the same),
one right after the other: no spaces are added and **no new line**. Numbers
print with up to 6 significant digits (`3.14159`, `1e+06`); integers print in
full.

### INPUT

```basic
INPUT "How many? ", N
INPUT $ANSWER
```

Asks the host for a value, with an optional prompt. Text given for a number
variable is converted (`"12 volts"` is 12, `"abc"` is 0). Whether there is
anyone to answer is up to the host: without one, `INPUT` is an error.

### IF ... THEN ... ELSEIF ... ELSE ... ENDIF

When `THEN` ends the line, the `IF` opens a block that goes on to `ENDIF`:

```basic
IF T > 30 THEN
    PRINT "hot\n"
ELSEIF T > 18 THEN
    PRINT "fine\n"
ELSEIF T > 5 THEN
    PRINT "cold\n"
ELSE
    PRINT "freezing\n"
ENDIF
```

The conditions are tried in order and the statements of the first true one
run; `ELSE` takes what is left. There may be any number of `ELSEIF` parts, or
none, and `ELSE` is optional: a block has one at most, as its last part.
`ELSEIF`, `ELSE` and `ENDIF` each start a line and may follow a label.
Blocks nest. Once a branch has been selected, a false single-line `IF` at
the end of that branch still skips the remaining branches of the outer block.

When a statement follows `THEN` on the same line, the `IF` is that line and
nothing more, and there is no `ENDIF`:

```basic
IF T > 30 THEN PRINT "hot\n"
IF LEVEL < 10 THEN @PUMP = 1 ELSE @PUMP = 0
IF N > 99 THEN N = 0  LAPS = LAPS + 1
```

Everything up to `ELSE`, or to the end of the line, depends on the condition:
in the last line `LAPS` only counts when `N` was reset. An `ELSE` on the line
belongs to the nearest `IF` before it. A comment is not a statement: `IF X
THEN REM why` still opens a block.

### FOR ... NEXT, EXITFOR

```basic
FOR I = 10 TO 1 STEP -3
    IF @STOP THEN
        EXITFOR
    ENDIF
    PRINT I, " "
NEXT
```

`STEP` is 1 if left out and may be negative or fractional, never zero. The
limit and the step are read once, when the loop starts. `NEXT` takes no
variable name: it closes the nearest `FOR`. A loop whose start is already past
its limit does not run. `EXITFOR` leaves the loop it is in. Loops nest 25 deep.

### GOTO, GOSUB, RETURN

```basic
    GOSUB 100
    GOTO 500
100 PRINT "in the subroutine\n"
    RETURN
500 PRINT "the end\n"
```

`GOTO` continues at a label. `GOSUB` does the same and remembers where it came
from, so that `RETURN` comes back. Subroutines nest 25 deep. A label that does
not exist is reported when the program is loaded, before anything runs.

### END and EXIT

`END` finishes what is running: the main program, or the `WHEN` line that was
woken. The program then rests until an event wakes one of its `WHEN` lines; a
program that has none is over. Reaching the end of the text is an `END`.

`EXIT` stops the program for good.

### WAIT

```basic
WAIT 2.5
```

Pauses for a number of seconds (fractions allowed, two days at most). The
device keeps doing everything else meanwhile.

### PUSH and POP

```basic
PUSH A
PUSH "text"
POP $S
POP A
```

A stack of up to 64 values, numbers or strings. What `POP` takes must fit the
variable.

### Strings

| Statement | Does |
|---|---|
| `STRCPY dest, list` | builds the list, as `PRINT` would, into `dest`: a string variable or a gate |
| `STRCAT $S, list` | appends the list to `$S` |
| `STRLEN N, text` | `N` = the number of characters of `text` |
| `STRCMP N, a, b` | `N` = -1, 0 or 1: `a` sorts before, the same as, or after `b` |
| `UCASE $S` | `$S` in upper case |
| `LCASE $S` | `$S` in lower case |
| `MID $D, text, first, count` | `$D` = `count` characters of `text` from the `first` (the first is 1) |
| `STR $D, base, number` | `$D` = the integer part of `number` as text, in base 10, 8 or 16 |
| `VAL N, base, text` | `N` = the number that `text` starts with, in base 10, 8 or 16, after any spaces and one sign, `-` or `+`; 0 if none |

```basic
$A = "Hello"
STRCAT $A, ", ", "world"
UCASE $A                        REM HELLO, WORLD
MID $B, $A, 1, 5                REM HELLO
STRLEN N, $A                    REM 12
STR $H, 16, 255                 REM ff
VAL V, 10, "21.5 C"             REM 21.5
```

In bases 8 and 16 the number is taken as a 32-bit value: `STR $H, 16, -1`
gives `ffffffff`. A number too big to be an integer is written as `PRINT`
writes it: `STR $S, 10, 1e30` gives `1e+30`.

`DECIMALPOINT ","` sets the character that separates the fraction when a
number becomes text, in `PRINT` and in strings.

### Bits

```basic
SETBIT FLAGS, 3
RESETBIT FLAGS, 0
TOGGLEBIT @RELAYS, 2
```

Change one bit, 0 to 31, of a number variable or a gate. A bit that is not
one of those changes nothing.

### Tracing

`TRACEALL` prints each statement before it runs; `NOTRACE` stops that.

## Events: WHEN, AFTER and gates

A **gate** is a named value that belongs to the device: a sensor reading, an
output, a setting. The program reads `@TEMPERATURE` and assigns `@HEATER = 1`;
what those names mean is decided by the host. A program may only write to the
gates the host lets it write. `READGATE @G` reads a gate just to refresh it.

A **`WHEN` line** is a piece of program that runs when something changes:

```basic
REM Main program: runs once
@HEATER = 0
END

REM Wakes whenever @TEMPERATURE changes
WHEN @TEMPERATURE < 18 THEN
    @HEATER = 1
    PRINT $TIME, " heating on\n"
END

WHEN @TEMPERATURE > 21 THEN
    @HEATER = 0
    PRINT $TIME, " heating off\n"
END
```

How it works:

- The main program runs from the top to its `END`, or to the first `WHEN`
  line if that comes first. After that the program rests.
- When a gate named in the condition of a `WHEN` line changes, that line
  wakes. If the condition is true, the statements after `THEN` run, up to
  `END`. If it is false, nothing happens.
- A `WHEN` line runs when it is woken, and only then. A program may be made
  of `WHEN` lines alone, with no main program before them, and what is running
  ends at the next `WHEN` line as it does at `END`.
- A change that arrives while something is running waits for its `END`:
  `WHEN` lines never interrupt each other.
- `WHEN` lines that are due take turns, going round the program in the order
  they are written: after a line has run, the next is the first one that is
  due further down, and after the last line comes the first. So a line that
  is woken again every time it runs (a reading that never rests) does not
  keep the others waiting. When no line is due the turn goes back to the top:
  lines that are woken together while the program rests run in the order they
  are written. Turns are taken at `END`: a line whose statements never get
  there does keep the others waiting.
- The first value a gate ever gets counts as a change.
- A change the program itself makes (`@HEATER = 1`) wakes the `WHEN` lines
  that name `@HEATER`.

**A `WHEN` line looks at the present.** When it runs, it sees the gates as
they are at that moment. If a gate changed twice before the line could run,
the line runs once and finds the last value; a value that came and went in
between is never seen. That is what control needs, since it never acts on old
news, and it is not a way to count: a short pulse or a peak that must not be
missed has to be caught by the device and offered as a gate of its own
(`@PULSES`, `@PEAK`).

The same rule explains what happens when a gate changes while the statements
of its own `WHEN` are running: the line runs again after their `END`, if the
condition still holds. A reading keeps moving while a program acts on it, so a
`WHEN` that takes time usually wants a rest before its `END`:

```basic
REM Ten seconds of water, then a minute for it to soak in
WHEN @MOISTURE < 30 THEN
    @VALVE = 1
    WAIT 10
    @VALVE = 0
    WAIT 60
END
```

Without the second `WAIT` the valve would open again at once, for as long as
the soil was dry and the reading moved.

**`AFTER`** makes an assignment later:

```basic
@LAMP = 1
@LAMP = 0 AFTER 30         REM off again in 30 seconds
NOAFTER @LAMP              REM ...unless cancelled
```

The value is computed now and assigned when the time comes, to a number
variable or a gate. A variable has one pending assignment at a time: a new
`AFTER` replaces the old one. Up to 8 can be pending at once. Together with
`WHEN` this makes timeouts and delays without loops: an assignment to a gate,
when it is made, wakes the `WHEN` lines that name that gate. One to a variable
wakes nothing, since a line is woken by gates and by nothing else: a line that
has `AND READY = 1` in its condition is not looked at again when `READY`
becomes 1, only when one of its gates next changes.

The assignment is made when its time comes, also while the program is in a
`WAIT` or waiting for the network. It is not made if the program has ended by
then: an `AFTER` is a convenience, and whatever must go off for safety has to
be the device's job, not the program's.

## Words from the host

The host adds commands and functions to the language: these are called
*words*. Which ones exist depends on the device; the ones that come with
mpBASIC (pins, serial ports, sockets) are in [modules.md](modules.md).

A word is used as a function, in an expression:

```basic
IF PIN(4) = 1 THEN
    LEVEL = ADC(34) / 65535 * 100
ENDIF
```

or as a statement, with its arguments after it. What it returns, if anything,
is left in `RESULT` (a number) or `$RESULT` (a string):

```basic
PINSET 2, 1
UARTWRITE 1, "AT\r\n"
PRINT RESULT, " bytes sent\n"
```

A word takes up to 8 arguments. Some words take time, such as reading from a
socket. Those are used either as a statement or as everything to the right of
an `=`, not in the middle of an expression:

```basic
$LINE = SOCKLINE(S)             REM right
PRINT SOCKLINE(S)               REM error
```

## Unicode

Program text and strings are UTF-8.

- Strings hold any character: `"ação"`, `"größe"`, `"日本語"`, `"🙂"`.
- `STRLEN` and `MID` count **characters**, not bytes: `STRLEN N, "ação"` is 4.
  A character here is a Unicode code point.
- Names may use letters of any alphabet: `Pressão = 3`, `$Região`, `@Nível`,
  `温度`.
- Upper and lower case are the same for ASCII letters and for the accented
  letters of Latin-1 (`á à â ã ä ç é ê í ñ ó ô õ ö ú ü` and the like): `Pressão`
  and `PRESSÃO` are one variable, and `UCASE`/`LCASE` convert them. Letters of
  other alphabets have no case here: they are taken as written.
- **Limits are in bytes**: a string holds 255 bytes, which is 255 ASCII
  characters, or about 127 accented letters, or 63 emoji.
- Text that arrives from outside and is not valid UTF-8 (a device that sends
  Latin-1, binary data) shows a `?` in place of each bad byte.
- A byte order mark at the start of the program is ignored.

## Limits

They are what keeps a program from taking more than its share of a small
device.

| | Limit |
|---|---|
| String value | 255 bytes |
| String literal in the program | 127 bytes |
| Name of a variable | 47 bytes |
| Integer | 64 bits, then floating point |
| Parentheses and other nesting in an expression | 24 |
| `IF` blocks inside one another | 32 |
| `FOR` loops inside one another | 25 |
| `GOSUB`s inside one another | 25 |
| Values on the `PUSH` stack | 64 |
| Assignments waiting on `AFTER` | 8 |
| Arguments of a word | 8 |
| Longest `WAIT` or `AFTER` | 2 days |
| Variables in a program | 1024 |
| Elements of all the arrays of a program | 1000, unless the host chose another number |
| Labels in a program | 1024 |
| `WHEN` lines in a program | 255 |

## Errors

An error stops the program. The host receives a message and the line number.
Some are found when the program is loaded, before it runs: unbalanced
`IF`/`ENDIF` and `FOR`/`NEXT`, labels that do not exist or are repeated,
unbalanced parentheses, strings that are not closed, characters that mean
nothing.

| Message | Usual cause |
|---|---|
| `Unknown command, or equals sign missing (X)` | a mistyped command; a word the host did not provide |
| `Syntax error (X)` | something left over after a complete statement |
| `Expression expected` | a statement or an operator with nothing after it |
| `(X) is not a number or variable` | an operator or keyword where a value should be |
| `Number expected` | text used in arithmetic or given to a number variable |
| `Division by zero` | `/` or `%` with a divisor of 0, or 0 raised to a negative power: test it first, in an `IF` of its own |
| `Negative number to a power that is not whole` | `X ^ 0.5` and the like with `X` below 0: test it first, as for a division |
| `Can not compare a string and a number` | `<` or `>` between the two |
| `String too big` | more than 255 bytes (127 in a literal) |
| `IF without ENDIF`, `FOR without NEXT`, ... | blocks that do not match |
| `ELSE, ELSEIF or ENDIF without IF` | the same; often an `IF` with a statement after `THEN`, which is complete on its line and takes no `ENDIF` |
| `ELSE after ELSE`, `ELSEIF after ELSE` | a block has one `ELSE`, and it is the last part |
| `(X) is not an array, a function or a command` | a name followed by `(` that is none of them: an array without its `DIM`, or a word the host did not provide |
| `Index out of range (X)` | an element the array does not have |
| `(X) is an array: it needs an index` | the name of an array used as if it were a plain variable |
| `Too many array elements (X)` | a `DIM` that goes beyond what the host allows |
| `Undefined label (N)` | `GOTO` or `GOSUB` to a label that is not there |
| `Too many nested GOSUBs` | usually a `GOSUB` that should be a `GOTO`, or a missing `RETURN` |
| `Gates are read only` | the host does not let programs write gates |
| `INPUT is not available` | the host has no one to ask |
| `An async word must be the whole statement, or all that is assigned` | a word that takes time, used inside an expression or with something after it: assign its result to a variable, then compute with that |

Errors raised by the host's own code (a pin that is not allowed, a port that
is not open) arrive the same way, with the host's message.
