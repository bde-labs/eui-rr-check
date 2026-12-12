import os
import subprocess
import unittest

from eui_rr_check.cli import check_bytes


class CheckTests(unittest.TestCase):
    def verdicts(self, values, code, output):
        for value in values:
            with self.subTest(value=value):
                data = value.encode("utf-8") if isinstance(value, str) else value
                self.assertEqual(check_bytes(data), (code, output))

    def command(self, *args, module="eui_rr_check"):
        result = subprocess.run(["python3", "-B", "-m", module, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return result.returncode, result.stdout, result.stderr

    def test_clean_both_lengths_and_cases(self):
        self.verdicts(["EUI48 02-11-22-33-44-55", "EUI64 02-11-22-33-44-55-66-77", "eui48 aa-bb-cc-dd-ee-ff", "Eui64 AA-BB-CC-DD-EE-FF-00-11"], 0, b"")

    def test_clean_without_type(self):
        self.verdicts(["02-11-22-33-44-55", "02-11-22-33-44-55-66-77", "0a-0b-0c-0d-0e-0f", "00-00-00-00-00-00", "02-00-00-00-00-00", "ff-ff-ff-ff-ff-ff-ff-ff"], 0, b"")

    def test_clean_whitespace_crlf_and_no_newline(self):
        self.verdicts(["\tEUI48\t02-11-22-33-44-55 \t\r\n", "EUI48   02-11-22-33-44-55\n", "EUI48 02-11-22-33-44-55"], 0, b"")

    def test_usage_missing_extra_and_dash_h(self):
        self.assertEqual(self.command(), (2, b"", b"usage\n"))
        self.assertEqual(self.command("one", "two"), (2, b"", b"usage\n"))
        self.assertEqual(self.command("-h"), (2, b"", b"unreadable\n"))

    def test_unreadable_missing_and_directory(self):
        for path in ("missing-file", "."):
            with self.subTest(path=path):
                self.assertEqual(self.command(path), (2, b"", b"unreadable\n"))

    def test_too_long_beats_nul(self):
        self.verdicts([b"A" * 4097, b"\x00" + b"A" * 4096], 1, b"error too-long\n")
        self.verdicts([b"A" * 4096], 1, b"error bad-count\n")

    def test_bad_encoding_nul_and_non_utf8(self):
        self.verdicts([b"\x00", b"\xff"], 1, b"error bad-encoding\n")

    def test_bad_shape_lines_bom_and_extra_tokens(self):
        self.verdicts(["", " ", "\n", "line\n\n", "\r", "a\rb", "line\r\n\n", "\ufeff02-11-22-33-44-55", "EUI48", "eui64", "a b c", "IN EUI48 02-11-22-33-44-55", "EUI48 EUI64 02-11-22-33-44-55-66-77", "02 11 22 33 44 55", "02-11-22-33-44-55 ; note", "FOO 02-11-22-33-44-55 extra"], 1, b"error bad-shape\n")

    def test_bad_type(self):
        self.verdicts(["FOO 02-11-22-33-44-55", "108 02-11-22-33-44-55", "EUI48. 02-11-22-33-44-55", "EUI-48 02-11-22-33-44-55", "\u00c9UI48 02-11-22-33-44-55"], 1, b"error bad-type\n")

    def test_bad_separator_before_count(self):
        self.verdicts(["EUI48 02:11:22:33:44:55", "02.11.22.33.44.55", "02-11:22-33-44-55", "02:11:22", "EUI64 02:11:22:33:44:55:66:77"], 1, b"error bad-separator\n")

    def test_bad_count(self):
        self.verdicts(["02-11-22-33-44", "02-11-22-33-44-55-66", "02-11-22-33-44-55-66-77-88", "EUI48 02-11-22-33-44-55-66-77", "EUI64 02-11-22-33-44-55", "02_11_22_33_44_55", "\u2010".join(["02"] * 6), "EUI48 EUI48"], 1, b"error bad-count\n")

    def test_bad_digit(self):
        self.verdicts(["2-11-22-33-44-55", "022-11-22-33-44-55", "0g-11-22-33-44-55", "0+-11-22-33-44-55", "02-11-22-33-44-55;", "\uff10\uff12-11-22-33-44-55", "02-11-22-33-44-5\ufeff5", "(02-11-22-33-44-55)"], 1, b"error bad-digit\n")

    def test_hyphen_edges(self):
        self.verdicts(["02-11-22-33-44--55", "02-11-22-33-44-55-", "------"], 1, b"error bad-count\n")
        self.verdicts(["02-11-22-33-44-", "-02-11-22-33-44", "-----"], 1, b"error bad-digit\n")

    def test_vertical_tab_is_not_a_separator(self):
        self.verdicts(["02-11-22-33-44-55\v", "EUI48\v02-11-22-33-44-55"], 1, b"error bad-digit\n")

    def test_address_not_echoed(self):
        self.verdicts(["EUI48 02-11-22-33-44-5a extra"], 1, b"error bad-shape\n")
        self.verdicts(["02-11-22-33-44-5a extra"], 1, b"error bad-type\n")

    def test_commands_match_on_samples(self):
        for path, expected in (("samples/clean.txt", (0, b"", b"")), ("samples/failing.txt", (1, b"error bad-separator\n", b""))):
            for module in ("eui_rr_check", "eui_rr_check.cli"):
                with self.subTest(path=path, module=module):
                    self.assertEqual(self.command(path, module=module), expected)


if __name__ == "__main__":
    unittest.main()
