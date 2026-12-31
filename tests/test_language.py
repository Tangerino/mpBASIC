"""The language: expressions, statements, strings, limits and errors."""

import time

import mpbasic
from helpers import out_of, error_of, eq, check_table, check_errors


def test_arithmetic():
    check_table([
        ("PRINT 1+2*3", "7"),
        ("PRINT (1+2)*3", "9"),
        ("PRINT 10/4", "2.5"),
        ("PRINT 10/5", "2"),
        ("PRINT 7 % 3", "1"),
        ("PRINT -7 % 3", "-1"),
        ("PRINT 7.9 % 3", "1"),
        ("PRINT 2^10", "1024"),
        ("PRINT 2^0.5", "1.41421"),
        ("PRINT 2^3^2", "512"),
        ("PRINT 2^-1", "0.5"),
        ("PRINT -2^2", "4"),
        ("PRINT - - 3", "3"),
        ("PRINT +3", "3"),
        ("PRINT 1.5 + 1.5", "3"),
        ("PRINT 0.1 + 0.2", "0.3"),
        ("PRINT 3 MIN 9, 3 MAX 9", "39"),
        # MIN and MAX bind less than + and -.
        ("PRINT 2 + 3 MAX 4, 2 MAX 3 + 4", "57"),
    ])
    # Dividing by zero stops the program: it does not give a number.
    check_errors([
        ("PRINT 1/0", "Division by zero", 1),
        ("PRINT 1.5 / 0", "Division by zero", 1),
        ("PRINT 1 / 0.0", "Division by zero", 1),
        ("PRINT 7 % 0", "Division by zero", 1),
        ("X = 4\nY = 10 / (X - 4)", "Division by zero", 2),
        # % works on whole numbers: 0.4 is 0 there.
        ("PRINT 7 % 0.4", "Division by zero", 1),
        ("DIM A(2)\nA(1) = 5 / A(0)", "Division by zero", 2),
        # Zero to a negative power is one divided by zero.
        ("PRINT 0 ^ -1", "Division by zero", 1),
        ("PRINT 0 ^ -0.5", "Division by zero", 1),
        ("PRINT 0.0 ^ -2", "Division by zero", 1),
        ("X = 3\nY = (X - 3) ^ (1 - X)", "Division by zero", 2),
    ])
    check_table([
        ("PRINT 0 / 5, 0 % 5", "00"),
        ('X = 0\nIF X <> 0 THEN PRINT 10 / X ELSE PRINT "none"', "none"),
    ])


def test_numbers():
    check_table([
        ("PRINT 0x1F", "31"),
        ("PRINT 0xffffffff", "4294967295"),
        ("PRINT 1.5e3", "1500"),
        ("PRINT 1e-3", "0.001"),
        ("PRINT 2E+2", "200"),
        ("PRINT 1e3-1", "999"),
        # Integers are exact...
        ("PRINT 123456789012", "123456789012"),
        ("PRINT 9007199254740993 + 1", "9007199254740994"),
        ("PRINT 3000000000 * 3", "9000000000"),
        # ...up to 64 bits: past that they become floats.
        ("PRINT 9223372036854775807 + 1", "9.22337e+18"),
        ("PRINT 1000000 * 1000000 * 1000000 * 1000000", "1e+24"),
        ("PRINT 1000000.0", "1e+06"),
        ("PRINT 1000000", "1000000"),
    ])
    check_errors([
        ("PRINT 12abc", "Invalid number (12abc)", 1),
        ("PRINT 1.2.3", "Invalid number (1.2.3)", 1),
        ("PRINT .5", "Invalid token (.5)", 1),
    ])


def test_comparison_and_logic():
    check_table([
        ("PRINT 1 < 2, 2 < 1, 2 <= 2, 3 >= 4, 3 > 2", "10101"),
        ("PRINT 3 = 3, 3 <> 3, 3 = 3.0", "101"),
        ('PRINT "a" = "a", "a" <> "a", "a" < "b", "b" <= "a"', "1010"),
        ('PRINT "1" = 1, "1" <> 1', "01"),
        ("PRINT 1 AND 0, 1 AND 2, 0 OR 0, 0 OR 5", "0101"),
        ("PRINT NOT 0, NOT 1, NOT 1 = 2", "101"),
        ("PRINT 1 = 1 AND 2 = 2, 1 = 2 OR 2 = 2", "11"),
        ("PRINT NOT 1 = 1 OR 1", "1"),
        ("PRINT 1 OR 0 AND 0", "1"),
    ])


def test_bits():
    check_table([
        ("PRINT 5 & 3, 5 | 3, 5 XOR 3", "176"),
        ("PRINT ~0, ~5", "-1-6"),
        ("PRINT 1 << 4, 256 >> 4, -16 >> 2", "1616-4"),
        ("PRINT 1 << 31", "-2147483648"),
        ("PRINT 1 << 32, 1 << -1", "00"),
        ("PRINT 1 + 2 << 2", "12"),
        ("PRINT 1 | 2 & 3", "3"),
        ("PRINT 0xF0 & 0x3C | 1", "49"),
        ("X = 0\nSETBIT X, 3\nSETBIT X, 0\nPRINT X", "9"),
        ("X = 9\nRESETBIT X, 0\nPRINT X", "8"),
        ("X = 8\nTOGGLEBIT X, 3\nTOGGLEBIT X, 1\nPRINT X", "2"),
        ("X = 0\nSETBIT X, 31\nPRINT X", "-2147483648"),
        ("X = 5\nSETBIT X, 32\nPRINT X", "5"),
    ])


def test_functions():
    check_table([
        ("PRINT ABS(-3), ABS(3), ABS(-2.5)", "332.5"),
        ("PRINT SQRT(16), SQRT(2)", "41.41421"),
        ("PRINT FLOOR(2.7), FLOOR(-2.5), FLOOR(3)", "2-33"),
        ("PRINT LOG(100), LN(1)", "20"),
        ("PRINT SIN(0), COS(0)", "01"),
        ("PRINT ABS(-3) + SQRT(16) * 2", "11"),
        ("PRINT sqrt 16", "4"),
        ("X = -4\nPRINT ABS(X) ^ 2", "16"),
    ])
    check_errors([
        ("PRINT SQRT(-1)", "math domain error", 1),
        ('PRINT ABS("a")', "Number expected", 1),
    ])


def test_precedence_of_minus():
    # A sign binds tighter than any operator, as in the original.
    eq(out_of("PRINT 2 - -3, 2 * -3, -2 ^ 2"), "5-64")


def test_strings_in_expressions():
    check_table([
        ('PRINT "a" + "b"', "ab"),
        ('$A = "x"\n$B = $A + "y" + $A\nPRINT $B', "xyx"),
        ('$A = "x"; 1; "y"; 2.5\nPRINT $A', "x1y2.5"),
        ('$A = "abc"\nIF $A = "abc" THEN\nPRINT "same"\nENDIF', "same"),
        ('$A = 12\nPRINT $A + "3"', "123"),
        ('PRINT "tab\\tquote\\"back\\\\"', 'tab\tquote"back\\'),
        ('PRINT "a\\nb"', "a\nb"),
        ('PRINT "caf\xe9 \u00e7"', "caf\xe9 \u00e7"),
    ])
    check_errors([
        ('PRINT 1 + "a"', "Number expected", 1),
        ('PRINT "a" * 2', "Number expected", 1),
        ('PRINT "a" < 1', "Can not compare a string and a number", 1),
        ('X = "a"', "Number expected", 1),
        ('PRINT "abc', 'Missing string termination character (")', 1),
        ('PRINT "a\\qb"', "Invalid use of character (\\)", 1),
    ])


def test_print_lists():
    check_table([
        ("PRINT", ""),
        ('PRINT "a"; 1, "b"', "a1b"),
        ('X = 3\nPRINT "x=", X, "\\n"', "x=3\n"),
        ("PRINT -1", "-1"),
        ('PRINT "a" + "b"; "c"', "abc"),
        ("PRINT 1;2;3", "123"),
        ('PRINT "a",', "a"),
        ("PRINT 1\nPRINT 2", "12"),
    ])
    check_errors([
        ("PRINT 1 2", "Syntax error (2)", 1),
    ])


def test_variables():
    check_table([
        ("x = 5\nPRINT X, x", "55"),
        ("Counter1 = 2\ncounter1 = COUNTER1 + 1\nPRINT Counter1", "3"),
        ("PRINT NEVERSET", "0"),
        ('PRINT "[", $NEVERSET, "]"', "[]"),
        ("my_var = 7\nPRINT MY_VAR", "7"),
        ("print 1\nPrInT 2", "12"),
    ])
    check_errors([
        ("X 1", "Unknown command, or equals sign missing (X)", 1),
        ("FOO", "Unknown command, or equals sign missing (FOO)", 1),
        ("X = 1\n= 2", "Syntax error (=)", 2),
        ("X = ", "Expression expected", 1),
        ("A" * 60 + " = 1", "Name too big (" + "A" * 47 + ")", 1),
        ("X = 1 # 2", "Invalid token (#)", 1),
    ])


def test_if():
    check_table([
        ('A = 5\nIF A > 3 THEN\nPRINT "big"\nELSE\nPRINT "small"\nENDIF\nPRINT "."', "big."),
        ('A = 1\nIF A > 3 THEN\nPRINT "big"\nELSE\nPRINT "small"\nENDIF\nPRINT "."', "small."),
        ('IF 0 THEN\nPRINT "a"\nENDIF\nPRINT "."', "."),
        # Nested: the ELSE and ENDIF of an inner block are not the outer one's.
        ('IF 0 THEN\nIF 1 THEN\nPRINT "a"\nELSE\nPRINT "b"\nENDIF\nELSE\nPRINT "c"\nENDIF', "c"),
        ('IF 1 THEN\nIF 0 THEN\nPRINT "a"\nELSE\nPRINT "b"\nENDIF\nELSE\nPRINT "c"\nENDIF', "b"),
        ('IF 1 THEN\nIF 1 THEN\nPRINT "a"\nENDIF\nPRINT "b"\nELSE\nPRINT "c"\nENDIF', "ab"),
        # Skipped text may hold the words in a comment.
        ('IF 0 THEN\nREM ELSE ENDIF\nPRINT "a"\nENDIF\nPRINT "."', "."),
        ('IF "x" = "x" AND 2 > 1 THEN\nPRINT "ok"\nENDIF', "ok"),
    ])
    check_errors([
        ("IF 1 THEN\nPRINT 1", "IF without ENDIF", 0),
        ("PRINT 1\nENDIF", "ELSE, ELSEIF or ENDIF without IF", 2),
        ("ELSE", "ELSE, ELSEIF or ENDIF without IF", 1),
        ("ELSEIF 1 THEN", "ELSE, ELSEIF or ENDIF without IF", 1),
        ("IF 1 THEN\nPRINT 1 ENDIF", "ENDIF must start a line", 2),
        ("IF 1 THEN\nPRINT 1 ELSEIF 0 THEN\nENDIF", "ELSEIF must start a line", 2),
        ("IF 1 THEN\nELSEIF 0\nENDIF", "THEN expected", 2),
        ("IF 1 IF 2 THEN\nENDIF", "THEN expected", 1),
        ("IF 1\nPRINT 1\nENDIF", "THEN expected", 1),
        ("X = 1\nTHEN", "THEN without IF or WHEN", 2),
    ])


def test_elseif():
    prog = ('IF A > 10 THEN\nPRINT "big"\nELSEIF A > 5 THEN\nPRINT "medium"\n'
            'ELSEIF A > 1 THEN\nPRINT "small"\nELSE\nPRINT "tiny"\nENDIF\nPRINT "."')
    check_table([
        ("A = 11\n" + prog, "big."),
        ("A = 6\n" + prog, "medium."),
        ("A = 2\n" + prog, "small."),
        ("A = 1\n" + prog, "tiny."),
        # No ELSE part: nothing runs if no condition is true.
        ('IF 0 THEN\nPRINT "a"\nELSEIF 0 THEN\nPRINT "b"\nENDIF\nPRINT "."', "."),
        ('IF 0 THEN\nPRINT "a"\nELSEIF 1 THEN\nPRINT "b"\nENDIF\nPRINT "."', "b."),
        # Only the first true part runs, and later conditions are not evaluated.
        ('IF 1 THEN\nPRINT "a"\nELSEIF 1 THEN\nPRINT "b"\nELSE\nPRINT "c"\nENDIF', "a"),
        ('IF 0 THEN\nPRINT "a"\nELSEIF 1 THEN\nPRINT "b"\nELSEIF "x" > 1 THEN\nPRINT "c"\nENDIF', "b"),
        # A block inside a part, and a part that is skipped with a block inside.
        ('IF 0 THEN\nIF 1 THEN\nPRINT "a"\nELSEIF 1 THEN\nPRINT "b"\nENDIF\n'
         'ELSEIF 1 THEN\nIF 0 THEN\nPRINT "c"\nELSEIF 1 THEN\nPRINT "d"\nENDIF\nPRINT "e"\n'
         'ELSE\nPRINT "f"\nENDIF', "de"),
        # A statement may follow on the line of ELSEIF and of ELSE.
        ('IF 0 THEN\nPRINT "a"\nELSEIF 1 THEN PRINT "b"\nPRINT "c"\nELSE PRINT "d"\nENDIF', "bc"),
        ('IF 0 THEN\nPRINT "a"\nELSEIF 0 THEN PRINT "b"\nPRINT "c"\nELSE PRINT "d"\nENDIF', "d"),
        # Labels do not get in the way.
        ('IF 0 THEN\nPRINT "a"\n10 ELSEIF 1 THEN\nPRINT "b"\n20 ELSE\nPRINT "c"\n30 ENDIF', "b"),
        ('IF 1 THEN\nPRINT "a"\n10 ELSE\nPRINT "c"\n30 ENDIF\nPRINT "."', "a."),
    ])
    # An error in the condition of an ELSEIF is reported on its line.
    eq(error_of('A = 1\nIF 0 THEN\nPRINT 1\nELSEIF "x" > 1 THEN\nPRINT 2\nENDIF')[1], 4)
    # A block has one ELSE, and that is its last part: found when the program
    # is loaded, whichever way it would run.
    check_errors([
        ('IF 0 THEN\nPRINT "a"\nELSE\nPRINT "b"\nELSE\nPRINT "c"\nENDIF', "ELSE after ELSE", 5),
        ('IF 1 THEN\nPRINT "a"\nELSE\nPRINT "b"\nELSEIF 1 THEN\nPRINT "c"\nENDIF', "ELSEIF after ELSE", 5),
        ('IF 1 THEN\nIF 0 THEN\nELSE\nENDIF\nELSE\nIF 1 THEN\nELSE\nENDIF\nELSE\nENDIF', "ELSE after ELSE", 9),
        ('IF 1 THEN\nELSE\nIF 1 THEN\nENDIF\nELSEIF 1 THEN\nENDIF', "ELSEIF after ELSE", 5),
    ])
    # Each block has its own, however they are nested or follow one another.
    check_table([
        ('IF 0 THEN\nIF 1 THEN\nPRINT "a"\nELSE\nPRINT "b"\nENDIF\nELSE\n'
         'IF 0 THEN\nPRINT "c"\nELSE\nPRINT "d"\nENDIF\nENDIF', "d"),
        ('IF 1 THEN\nPRINT "a"\nELSE\nPRINT "b"\nENDIF\nIF 0 THEN\nPRINT "c"\nELSE\nPRINT "d"\nENDIF', "ad"),
        ('IF 0 THEN\nPRINT "a"\nELSEIF 0 THEN\nPRINT "b"\nELSE\nIF 0 THEN\nPRINT "c"\n'
         'ELSEIF 1 THEN\nPRINT "d"\nELSE\nPRINT "e"\nENDIF\nENDIF', "d"),
    ])
    # Blocks go 32 deep.
    eq(out_of("IF 1 THEN\n" * 32 + 'PRINT "in"\n' + "ENDIF\n" * 32), "in")
    eq(error_of("IF 1 THEN\n" * 33 + 'PRINT "in"\n' + "ENDIF\n" * 33), ("Too many nested IF blocks", 33))


def test_inline_if_before_outer_elseif():
    for outer, inner, expected in ((0, 0, "B"), (0, 1, "B"), (1, 0, ""), (1, 1, "A")):
        lines = [
            "IF %d THEN" % outer,
            'IF %d THEN PRINT "A"' % inner,
            "ELSEIF 1 THEN",
            'PRINT "B"',
            "ENDIF",
        ]
        for label in ("", "020 "):
            # Adding a jump target to the next arm must preserve fall-through.
            program = lines[:]
            program[2] = label + program[2]
            eq(out_of("\n".join(program)), expected)
    check_table([
        ('IF 0 THEN\nELSEIF "x" THEN\nIF "" THEN PRINT "bad"\n'
         'ELSEIF 1 / 0 THEN\nPRINT "bad"\nENDIF\nPRINT "."', "."),
    ])


def test_if_single_line():
    check_table([
        ('IF 1 THEN PRINT "a"\nPRINT "b"', "ab"),
        ('IF 0 THEN PRINT "a"\nPRINT "b"', "b"),
        ("X = 3\nIF X = 3 THEN X = 4\nPRINT X", "4"),
        ("10 X = X + 1\nIF X < 5 THEN GOTO 10\nPRINT X", "5"),
        # ELSE on the same line.
        ('IF 1 THEN PRINT "a" ELSE PRINT "b"\nPRINT "."', "a."),
        ('IF 0 THEN PRINT "a" ELSE PRINT "b"\nPRINT "."', "b."),
        # Everything up to ELSE, or to the end of the line, belongs to the IF.
        ('IF 1 THEN PRINT "a" PRINT "b" ELSE PRINT "c" PRINT "d"\nPRINT "."', "ab."),
        ('IF 0 THEN PRINT "a" PRINT "b" ELSE PRINT "c" PRINT "d"\nPRINT "."', "cd."),
        ('IF 0 THEN PRINT "a" PRINT "b"\nPRINT "."', "."),
        # An ELSE belongs to the nearest IF of the line.
        ('IF 1 THEN IF 0 THEN PRINT "a" ELSE PRINT "b"\nPRINT "."', "b."),
        ('IF 0 THEN IF 0 THEN PRINT "a" ELSE PRINT "b"\nPRINT "."', "."),
        ('IF 0 THEN IF 1 THEN PRINT "a" ELSE PRINT "b" ELSE PRINT "c"\nPRINT "."', "c."),
        ('IF 1 THEN IF 1 THEN PRINT "a" ELSE PRINT "b" ELSE PRINT "c"\nPRINT "."', "a."),
        ('IF 1 THEN IF 0 THEN PRINT "a" ELSE PRINT "b" ELSE PRINT "c"\nPRINT "."', "b."),
        # A comment after THEN does not make the IF a single line.
        ('IF 1 THEN REM why\nPRINT "a"\nENDIF', "a"),
        ('IF 0 THEN PRINT "a" REM ELSE PRINT "b"\nPRINT "."', "."),
        # Inside blocks, taken or skipped.
        ('IF 1 THEN\nIF 0 THEN PRINT "a" ELSE PRINT "b"\nPRINT "c"\nELSE\nPRINT "d"\nENDIF', "bc"),
        ('IF 0 THEN\nIF 1 THEN PRINT "a" ELSE PRINT "b"\nPRINT "c"\nELSE\nPRINT "d"\nENDIF', "d"),
        ('IF 0 THEN\nIF 1 THEN PRINT "a"\nELSEIF 1 THEN\nIF 0 THEN PRINT "b"\nPRINT "c"\nENDIF', "c"),
        ('IF 1 THEN\nPRINT "a"\nELSE\nIF 1 THEN PRINT "b"\nENDIF\nPRINT "."', "a."),
        # With a label, in a loop, with a jump.
        ('10 IF 1 THEN PRINT "a" ELSE PRINT "b"', "a"),
        ("FOR I = 1 TO 6\nIF I % 2 THEN PRINT I ELSE PRINT \"-\"\nNEXT", "1-3-5-"),
        ('IF 1 THEN GOTO 20 ELSE PRINT "a"\nPRINT "b"\n20 PRINT "c"', "c"),
        ('X = 5\nIF X > 3 THEN $S = "big" ELSE $S = "small"\nPRINT $S', "big"),
    ])
    check_errors([
        # What follows THEN on the line is the whole IF: there is no ENDIF.
        ("IF 1 THEN PRINT 1\nENDIF", "ELSE, ELSEIF or ENDIF without IF", 2),
        ("IF 1 THEN PRINT 1 ENDIF", "ENDIF must start a line", 1),
        ("PRINT 1 ELSE PRINT 2", "ELSE without IF", 1),
        ("IF 1 THEN PRINT 1 ELSE PRINT 2 ELSE PRINT 3", "ELSE without IF", 1),
        ("IF 1 THEN IF 2 THEN\nPRINT 1\nENDIF", "A block IF can not start inside a single-line IF", 1),
    ])


def test_arrays():
    check_table([
        # DIM A(3) makes elements 0 to 3, all 0; strings start empty.
        ("DIM A(3)\nPRINT A(0), A(1), A(2), A(3)", "0000"),
        ('DIM $S(2)\nPRINT "[", $S(0), $S(2), "]"', "[]"),
        ("DIM A(3)\nA(0) = 7\nA(3) = A(0) * 2\nPRINT A(0), \" \", A(3), \" \", A(1)", "7 14 0"),
        ('DIM $S(2)\n$S(1) = "b"\n$S(2) = $S(1) + "c"\nPRINT $S(0), $S(1), $S(2)', "bbc"),
        # A string element takes a list, as a string variable does.
        ('DIM $S(1)\nX = 5\n$S(0) = "x=", X, "!"\nPRINT $S(0)', "x=5!"),
        # The index is any expression, and may use the array itself.
        ("DIM A(5)\nFOR I = 0 TO 5\nA(I) = I * I\nNEXT\nPRINT A(2 + 3), A(A(2)), A(A(1) + 1)", "25164"),
        ("DIM A(2)\nA(1) = 2\nA(A(1)) = 9\nPRINT A(2)", "9"),
        # A float as an index loses its fraction.
        ("DIM A(3)\nA(2.9) = 4\nPRINT A(2), A(5 / 2)", "44"),
        # Floats and big numbers are values like any other.
        ("DIM A(1)\nA(0) = 1.5\nA(1) = 2 ^ 40\nPRINT A(0) * 2, \" \", A(1)", "3 1099511627776"),
        # Number and string names are different arrays; a plain variable of
        # the other kind does not get in the way.
        ('DIM A(1), $A(1)\nA(1) = 3\n$A(1) = "x"\nPRINT A(1), $A(1)', "3x"),
        # Several in one DIM, the size from an expression.
        ("N = 4\nDIM A(N), B(N * 2)\nPRINT UBOUND(A), UBOUND(B)", "48"),
        ("DIM A(0)\nA(0) = 1\nPRINT A(0), UBOUND(A)", "10"),
        # DIM again makes the array anew.
        ("DIM A(2)\nA(2) = 5\nDIM A(4)\nPRINT A(2), UBOUND(A)", "04"),
        # In conditions, operators and functions.
        ('DIM A(2)\nA(1) = -3\nIF A(1) < 0 AND ABS(A(1)) = 3 THEN PRINT "ok"', "ok"),
        ("DIM A(2)\nA(0) = 3\nA(1) = 4\nPRINT SQRT(A(0) * A(0) + A(1) * A(1)), A(0) MAX A(1)", "54"),
        # Spaces before the index are allowed.
        ("DIM A (2)\nA (1) = 6\nPRINT A (1)", "6"),
        # A sum, the classic way.
        ("DIM A(4)\nFOR I = 0 TO UBOUND(A)\nA(I) = I + 1\nNEXT\n"
         "FOR I = 0 TO UBOUND(A)\nS = S + A(I)\nNEXT\nPRINT S", "15"),
        # Names are not case sensitive, and may have accents.
        ("DIM Preço(2)\npreço(1) = 3\nPRINT PREÇO(1), ubound(preço)", "32"),
    ])


def test_array_places():
    # Wherever a statement stores into a variable it can store into an element.
    check_table([
        ("DIM A(2)\nPUSH 7\nPOP A(1)\nPRINT A(1)", "7"),
        ('DIM $S(2)\nPUSH "x"\nPOP $S(1)\nPRINT $S(1)', "x"),
        ('DIM $S(2)\nSTRCPY $S(1), "ab", 1\nSTRCAT $S(1), "cd"\nPRINT $S(1)', "ab1cd"),
        ('DIM $S(2)\n$S(0) = "Ação"\nUCASE $S(0)\nPRINT $S(0)\nLCASE $S(0)\nPRINT $S(0)', "AÇÃOação"),
        ('DIM $S(2)\nMID $S(2), "abcdef", 2, 3\nPRINT $S(2)', "bcd"),
        ('DIM $S(2)\nSTR $S(1), 16, 255\nPRINT $S(1)', "ff"),
        ('DIM A(2)\nVAL A(1), 16, "ff"\nSTRLEN A(2), "abc"\nSTRCMP A(0), "a", "b"\nPRINT A(1), A(2), A(0)', "2553-1"),
        ("DIM A(2)\nSETBIT A(1), 3\nTOGGLEBIT A(1), 0\nRESETBIT A(1), 3\nPRINT A(1)", "1"),
        # Sources are expressions, so elements work there too.
        ('DIM $S(1)\n$S(1) = "hello"\nSTRLEN N, $S(1)\nMID $T, $S(1), 2, 2\nPRINT N, $T', "5el"),
        # The index is worked out once, before the rest of the statement.
        ("DIM A(3)\nI = 1\nPUSH 5\nPOP A(I + 1)\nPRINT A(2)", "5"),
    ])
    eq(out_of('DIM A(2), $S(2)\nINPUT A(1)\nINPUT "?", $S(2)\nPRINT A(1) + 1, $S(2)',
        input=lambda prompt: "41"), "4241")


def test_array_errors():
    check_errors([
        ("A(1) = 5", "(A) is not an array, a function or a command", 1),
        ("X = A(1)", "(A) is not an array, a function or a command", 1),
        ("PRINT NOSUCH(1)", "(NOSUCH) is not an array, a function or a command", 1),
        ("DIM A(3)\nA(4) = 1", "Index out of range (A)", 2),
        ("DIM A(3)\nX = A(-1)", "Index out of range (A)", 2),
        ("DIM A(3)\nX = A(1e12)", "Index out of range (A)", 2),
        ('DIM A(3)\nX = A("1")', "Number expected", 2),
        ("DIM A(3)\nA = 1", "(A) is an array: it needs an index", 2),
        ("DIM A(3)\nPRINT A", "(A) is an array: it needs an index", 2),
        ("DIM A(3)\nFOR A = 1 TO 2\nNEXT", "(A) is an array: it needs an index", 2),
        ("DIM A(3)\nFOR A(1) = 1 TO 2\nNEXT", "FOR needs a numerical variable", 2),
        ("DIM A(3)\nSTRLEN A, \"x\"", "(A) is an array: it needs an index", 2),
        ("DIM A(3)\nA(1) = 2 AFTER 1", "AFTER sets a variable, not an element of an array", 2),
        ('DIM A(3)\nA(1) = "x"', "Number expected", 2),
        ("DIM A(3\n", "Unbalanced parentheses", 1),
        ("DIM A(3)\nX = A(1", "Unbalanced parentheses", 2),
        ("DIM A", "DIM needs the number of the last element in parentheses", 1),
        ("DIM 5", "DIM needs the name of an array", 1),
        ("DIM @G(3)", "(@G) can not be an array", 1),
        ("DIM $TIME(3)", "($TIME) can not be an array", 1),
        ("DIM A(-1)", "Too many array elements (A)", 1),
        ("X = UBOUND(Y)", "(Y) is not an array", 1),
        ("X = UBOUND 3", "UBOUND needs the name of an array in parentheses", 1),
        ("X = UBOUND(3)", "UBOUND needs the name of an array in parentheses", 1),
        ("DIM A(2)\nX = UBOUND(A", "Unbalanced parentheses", 2),
        ("X = @G(1)", "(@G) is not an array, a function or a command", 1),
    ])
    # The program can have 1000 elements in all, unless the host says otherwise.
    eq(out_of("DIM A(499), B(499)\nPRINT UBOUND(B)"), "499")
    eq(error_of("DIM A(499), B(499)\nDIM C(0)"), ("Too many array elements (C)", 2))
    eq(error_of("DIM A(1000)"), ("Too many array elements (A)", 1))
    eq(error_of("DIM A(1e9)"), ("Too many array elements (A)", 1))
    # Making an array anew frees its elements first.
    eq(out_of("DIM A(999)\nDIM A(999)\nDIM A(9), B(989)\nPRINT UBOUND(A)"), "9")
    eq(out_of("DIM A(4999)\nPRINT UBOUND(A)", elements=5000), "4999")
    eq(error_of("DIM A(0)", elements=0), ("Too many array elements (A)", 1))
    eq(out_of("PRINT 1", elements=0), "1")


def test_for():
    check_table([
        ("FOR I = 1 TO 5\nPRINT I\nNEXT", "12345"),
        ("FOR I = 5 TO 1 STEP -2\nPRINT I\nNEXT", "531"),
        ("FOR I = 0 TO 1 STEP 0.25\nPRINT I, \" \"\nNEXT", "0 0.25 0.5 0.75 1 "),
        ("FOR I = 3 TO 1\nPRINT I\nNEXT\nPRINT \".\"", "."),
        ("FOR I = 1 TO 1\nPRINT I\nNEXT", "1"),
        ("FOR I = 1 TO 2\nFOR J = 1 TO 2\nPRINT I, J, \" \"\nNEXT\nNEXT", "11 12 21 22 "),
        # A loop that does not run is skipped with the loops inside it.
        ("FOR I = 1 TO 0\nFOR J = 1 TO 2\nPRINT J\nNEXT\nNEXT\nPRINT \".\"", "."),
        ("FOR I = 1 TO 9\nIF I = 3 THEN\nEXITFOR\nENDIF\nPRINT I\nNEXT\nPRINT \".\"", "12."),
        ("FOR I = 1 TO 3\nNEXT\nPRINT I", "4"),
        ("N = 3\nFOR I = 1 TO N * 2 STEP N - 1\nPRINT I\nNEXT", "135"),
        # Leaving a loop with GOTO and entering it again does not pile loops up.
        ("N = 0\n10 FOR I = 1 TO 3\nN = N + 1\nIF N < 60 THEN\nGOTO 10\nENDIF\nNEXT\nPRINT N", "62"),
    ])
    check_errors([
        ("FOR I = 1 TO 3\nPRINT I", "FOR without NEXT", 0),
        ("NEXT", "NEXT without FOR", 1),
        ("FOR I = 1 TO 3 STEP 0\nNEXT", "STEP value can not be zero", 1),
        ("FOR $A = 1 TO 3\nNEXT", "FOR needs a numerical variable", 1),
        ("FOR I = 1\nNEXT", "TO expected", 1),
        ("EXITFOR\nFOR I = 1 TO 2\nNEXT", "EXITFOR without FOR", 1),
        ("".join(["FOR A%d = 1 TO 1\n" % i for i in range(26)]) + "NEXT\n" * 26,
         "Too many nested FOR loops", 26),
    ])


def test_goto_gosub():
    check_table([
        ('GOTO 20\n10 PRINT "a"\nEND\n20 PRINT "b"\nGOTO 10', "ba"),
        ('GOSUB 100\nPRINT "back"\nEND\n100 PRINT "sub "\nRETURN', "sub back"),
        ('GOSUB 100\nGOSUB 100\nEND\n100 GOSUB 200\nRETURN\n200 PRINT "x"\nRETURN', "xx"),
        ("  30 X = X + 1\nIF X < 3 THEN\nGOTO 30\nENDIF\nPRINT X", "3"),
        ("GOTO 0x10\n0x10 PRINT 1", "1"),
    ])
    check_errors([
        ("GOTO 50", "Undefined label (50)", 1),
        ("X = 1\nGOSUB 7\n8 X = 2", "Undefined label (7)", 2),
        ("10 X = 1\n10 X = 2", "Duplicate label (10)", 2),
        ("RETURN", "RETURN without GOSUB", 1),
        ("10 GOSUB 10", "Too many nested GOSUBs", 1),
    ])


def test_label_spelling_and_source_order():
    check_table([
        ('90 PRINT "A"\nPRINT "B"\n10 PRINT "C"', "ABC"),
        ('GOTO 020\n20 PRINT "bad"\nEND\n020\nGOSUB 0XAf\nEND\n0xaF PRINT "ok"\nRETURN', "ok"),
        ('GOSUB 20\nGOSUB 020\nEND\n020 PRINT "B"\nRETURN\n20 PRINT "A"\nRETURN', "AB"),
    ])
    check_errors([
        ("20 REM target\nGOTO 020", "Undefined label (020)", 2),
        ("0xAf REM target\n0Xaf REM duplicate", "Duplicate label (0Xaf)", 2),
    ])


def test_push_pop():
    check_table([
        ("PUSH 1\nPUSH 2\nPOP A\nPOP B\nPRINT A, B", "21"),
        ('PUSH "txt"\nPUSH 2.5\nPOP X\nPOP $S\nPRINT $S, X', "txt2.5"),
    ])
    check_errors([
        ("POP X", "Program stack underflow", 1),
        ("PUSH 7\nPOP $S", "String expected", 2),
        ('PUSH "a"\nPOP X', "Number expected", 2),
        ("10 PUSH 1\nGOTO 10", "Program stack overflow", 1),
        ("POP 1", "POP needs a variable", 1),
    ])


def test_string_commands():
    check_table([
        ('STRCPY $A, "abc"\nPRINT $A', "abc"),
        ('X = 2\nSTRCPY $A, "v=", X, ";", X * 2.5\nPRINT $A', "v=2;5"),
        ('$A = "ab"\nSTRCAT $A, "cd", 1\nPRINT $A', "abcd1"),
        ('STRCMP R, "abc", "abc"\nPRINT R', "0"),
        ('STRCMP R, "abc", "abd"\nPRINT R', "-1"),
        ('STRCMP R, "b", "abc"\nPRINT R', "1"),
        ('STRCMP R, "ab", "abc"\nPRINT R', "-1"),
        ('$A = "hello"\nSTRLEN N, $A\nPRINT N', "5"),
        ('STRLEN N, ""\nPRINT N', "0"),
        ('$A = "Hello World 1"\nUCASE $A\nPRINT $A', "HELLO WORLD 1"),
        ('$A = "Hello World 1"\nLCASE $A\nPRINT $A', "hello world 1"),
        ('MID $B, "abcdef", 2, 3\nPRINT $B', "bcd"),
        ('MID $B, "abcdef", 5, 10\nPRINT $B', "ef"),
        ('MID $B, "abcdef", 9, 1\nPRINT "[", $B, "]"', "[]"),
        ("STR $S, 10, 255\nPRINT $S", "255"),
        ("STR $S, 16, 255\nPRINT $S", "ff"),
        ("STR $S, 8, 8\nPRINT $S", "10"),
        ("STR $S, 16, -1\nPRINT $S", "ffffffff"),
        ("STR $S, 10, 2.9\nPRINT $S", "2"),
        ('VAL N, 10, "42"\nPRINT N', "42"),
        ('VAL N, 10, " -3.5 volts"\nPRINT N', "-3.5"),
        ('VAL N, 10, "abc"\nPRINT N', "0"),
        ('VAL N, 16, "ff"\nPRINT N', "255"),
        ('VAL N, 16, "0x1F"\nPRINT N', "31"),
        ('VAL N, 8, "17"\nPRINT N', "15"),
        # A sign, in any of the three bases: a minus or a plus, and one only.
        ('VAL N, 10, "+42"\nPRINT N', "42"),
        ('VAL N, 16, "+ff"\nPRINT N', "255"),
        ('VAL N, 16, " +0x1F"\nPRINT N', "31"),
        ('VAL N, 16, "-ff"\nPRINT N', "-255"),
        ('VAL N, 8, "+17"\nPRINT N', "15"),
        ('VAL N, 8, " -17"\nPRINT N', "-15"),
        ('VAL N, 16, "+-ff"\nPRINT N', "0"),
        ('VAL N, 16, "-+ff"\nPRINT N', "0"),
        ('VAL N, 8, "+"\nPRINT N', "0"),
        ('VAL N, 10, "+-42"\nPRINT N', "0"),
        ('VAL N, 10, "1e3"\nPRINT N + 1', "1001"),
    ])
    check_errors([
        ('STRCPY X, "a"', "Destination string must be a gate or a string variable", 1),
        ('STRCPY $A "a"', "Comma sign expected", 1),
        ('MID $B, "abc", 0, 1', "Parameter should be greater than 0", 1),
        ("UCASE X", "String variable expected", 1),
        ('$A = "aaaaaaaaaa"\n10 STRCAT $A, $A\nGOTO 10', "String too big", 2),
        ('$A = "' + "a" * 127 + '"\n$B = $A + $A + $A', "String too big", 2),
        ('PRINT "' + "a" * 128 + '"', "String too big", 1),
    ])


def test_unicode():
    check_table([
        ('PRINT "ação, niño, größe, 日本語, 🙂"', "ação, niño, größe, 日本語, 🙂"),
        # Lengths and positions are in characters, not in bytes.
        ('STRLEN N, "ação"\nPRINT N', "4"),
        ('STRLEN N, "日本語🙂"\nPRINT N', "4"),
        ('MID $B, "ação é 🙂!", 2, 3\nPRINT $B', "ção"),
        ('MID $B, "日本語🙂x", 3, 2\nPRINT $B', "語🙂"),
        ('MID $B, "ação", 4, 9\nPRINT $B', "o"),
        ('MID $B, "ação", 5, 1\nPRINT "[", $B, "]"', "[]"),
        # Case is known for ASCII and for the accented letters of Latin-1.
        ('$A = "Ação é Ñandú ÿ ß 日本"\nUCASE $A\nPRINT $A', "AÇÃO É ÑANDÚ ÿ ß 日本"),
        ('$A = "AÇÃO É ÑANDÚ × ÷"\nLCASE $A\nPRINT $A', "ação é ñandú × ÷"),
        ('$A = "ação"\n$B = $A + " " + $A\nSTRLEN N, $B\nPRINT $B, N', "ação ação9"),
        ('PRINT "ação" = "ação", "ação" = "acao", "a" < "ç"', "101"),
        ('STRCMP R, "ação", "ação"\nPRINT R', "0"),
        # Names, which are the same in upper and lower case.
        ("Pressão = 3\nPRINT PRESSÃO + pressão", "6"),
        ('$Região = "sul"\nPRINT $REGIÃO', "sul"),
        ("über = 1\nÜBER = ÜBER + 1\nPRINT über", "2"),
        ("温度 = 21\nPRINT 温度 + 1", "22"),
        ("é = 1\n10 IF é < 3 THEN\né = é + 1\nGOTO 10\nENDIF\nPRINT É", "3"),
        # A byte order mark at the start of the text is skipped.
        ('\ufeffPRINT "ok"', "ok"),
    ])
    # A program in another encoding runs; what is not UTF-8 shows as "?".
    eq(out_of(b'PRINT "a\xe7b"'), "a?b")
    # The limit of a string is in bytes.
    eq(error_of('$A = "' + "ç" * 60 + '"\n$B = $A + $A\n$B = $B + $A'), ("String too big", 3))
    eq(error_of('\ufeffX = 1\nPRINT "é" +'), ("Expression expected", 2))


def test_decimal_point():
    eq(out_of('DECIMALPOINT ","\nPRINT 2.5, " ", 3\n$A = 0.5\nPRINT " ", $A'), "2,5 3 0,5")
    eq(error_of('DECIMALPOINT ".."'), ("DECIMALPOINT needs a string of one character", 1))


def test_program_text():
    check_table([
        ("REM nothing here\nPRINT 1\nREM PRINT 2", "1"),
        ("PRINT 1 REM a comment after a statement\nPRINT 2", "12"),
        ("X = 1\r\nPRINT X\r\n", "1"),
        ("X = 1\rPRINT X\r", "1"),
        ("PRINT 1\n\x1aPRINT 2\n", "1"),
        ("\n\n   \nPRINT 1\n\n", "1"),
        ("\tX = 2\n\tPRINT X", "2"),
        ("", ""),
        ("PRINT 1", "1"),
    ])
    eq(out_of("PRINT 1\nrem PRINT 2\nPRINT 3"), "13")
    eq(out_of(b"X = 4\nPRINT X\n"), "4")
    try:
        mpbasic.Basic(123)
        raise AssertionError("a number is not a program")
    except TypeError:
        pass


def test_end_and_exit():
    eq(out_of('PRINT "a"\nEND\nPRINT "b"'), "a")
    eq(out_of('PRINT "a"\nEXIT\nPRINT "b"'), "a")
    vm = mpbasic.Basic("X = 1\nEND\n")
    eq(vm.state(), mpbasic.READY)
    eq(vm.run(), None)
    eq(vm.state(), mpbasic.STOPPED)
    eq(vm.run(), None)


def test_trace():
    eq(out_of("TRACEALL\nX = 1\nNOTRACE\nPRINT X"), "X = 1\nNOTRACE\n1")


def test_input():
    asked = []

    def ask(prompt):
        asked.append(prompt)
        return " 42 "

    eq(out_of('INPUT "Value? ", X\nINPUT $S\nPRINT X + 1, "[", $S, "]"', input=ask), "43[ 42 ]")
    eq(asked, ["Value? ", ""])
    eq(error_of("INPUT X"), ("INPUT is not available", 1))
    eq(error_of("INPUT 5", input=ask), ("INPUT needs a variable", 1))


def test_wait():
    t0 = time.ticks_ms()
    eq(out_of('PRINT "a"\nWAIT 0.05\nPRINT "b"'), "ab")
    dt = time.ticks_diff(time.ticks_ms(), t0)
    assert 45 <= dt < 1000, dt
    vm = mpbasic.Basic("WAIT 10\n")
    ms = vm.run()
    assert 9000 < ms <= 10000, ms
    eq(vm.state(), mpbasic.WAITING)
    vm.stop()
    eq(vm.state(), mpbasic.STOPPED)


def test_steps():
    vm = mpbasic.Basic("10 X = X + 1\nGOTO 10\n")
    eq(vm.run(100), 0)
    eq(vm.state(), mpbasic.READY)
    eq(vm.get("X"), 50)
    eq(vm.run(100), 0)
    eq(vm.get("X"), 100)
    eq(vm.run(0), 0)
    eq(vm.get("X"), 100)
    vm.stop()
    eq(vm.run(100), None)
    eq(vm.get("X"), 100)
    # A negative count is no limit.
    vm = mpbasic.Basic("FOR I = 1 TO 5000\nNEXT\n")
    eq(vm.run(-1), None)
    eq(vm.get("I"), 5001)


def test_expression_depth():
    eq(out_of("PRINT " + "(" * 20 + "1" + ")" * 20), "1")
    eq(error_of("PRINT " + "(" * 30 + "1" + ")" * 30), ("Expression too complex", 1))
    eq(error_of("PRINT " + "-" * 30 + "1"), ("Expression too complex", 1))
    eq(error_of("PRINT (1 + 2"), ("Unbalanced parentheses", 1))
    eq(error_of("PRINT 1 + 2)"), ("Unbalanced parentheses", 1))


def test_error_line():
    eq(error_of("X = 1\nY = 2\nPRINT 1 +\nZ = 3"), ("Expression expected", 3))
    eq(error_of("X = 1\r\nY = 2\r\n\r\nPRINT 1 +\r\n"), ("Expression expected", 4))
    eq(error_of("X = 1\nPRINT X +\n"), ("Expression expected", 2))
    # An error stops the program for good.
    vm = mpbasic.Basic("PRINT 1 + \"a\"\n")
    try:
        vm.run()
        raise AssertionError("no error")
    except mpbasic.BasicError as e:
        eq(e.args, ("Number expected", 1))
    eq(vm.state(), mpbasic.STOPPED)
    eq(vm.run(), None)


def test_time():
    def clock():
        return (2026, 12, 24, 13, 5, 9, 3, 358)

    eq(out_of('PRINT $DATE, " ", $TIME', localtime=clock), "24/12/2026 13:05:09")
    eq(out_of('PRINT $DAY, $MONTH, $YEAR, $HOUR, $MINUTE, $SECOND', localtime=clock), "24122026130509")
    eq(out_of("PRINT DAY, MONTH, YEAR, HOUR, MINUTE, SECOND", localtime=clock), "2412202613" "59")
    eq(out_of("PRINT HOUR(0) + HOUR() + 1", localtime=clock), "27")
    eq(out_of("IF HOUR > 12 AND (MINUTE < 30) THEN\nPRINT 1\nENDIF", localtime=clock), "1")
    eq(error_of('$TIME = "x"', localtime=clock), ("($TIME) is read only", 1))
    # Without the callback the time is that of the system.
    assert len(out_of("PRINT $DATE")) == 10
    vm = mpbasic.Basic("A = CLOCK\nWAIT 0.03\nB = CLOCK - A\n")
    mpbasic.run_sync(vm)
    assert 25 <= vm.get("B") < 500, vm.get("B")


def test_statement_arguments():
    check_errors([
        ("SETBIT 1, 2", "Numerical variable expected", 1),
        ("STRLEN $A, \"x\"", "Numerical variable expected", 1),
        ("WAIT \"a\"", "Number expected", 1),
        ("READGATE X", "Gate name expected", 1),
        ("PRINT 1 +* 2", "(*) is not a number or variable", 1),
        ("X = PRINT", "(PRINT) is not a number or variable", 1),
        ("TO", "Syntax error (TO)", 1),
        ("X = 1 AFTER", "Expression expected", 1),
    ])
