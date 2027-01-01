import unittest

from token2022_decode import decode, parse_input, b58encode


class Decode(unittest.TestCase):
    def test_permissioned_burn(self):
        r = decode(bytes([46, 1, 8, 7, 6, 5, 4, 3, 2, 1]))
        self.assertEqual(r, {"instruction": "PermissionedBurn.Burn", "args": {"amount": 0x0102030405060708}})

    def test_permissioned_burn_checked(self):
        r = decode(bytes([46, 2, 0xE8, 3, 0, 0, 0, 0, 0, 0, 6]))
        self.assertEqual(r["args"], {"amount": 1000, "decimals": 6})

    def test_permissioned_burn_initialize(self):
        r = decode(bytes([46, 0]) + bytes(32))
        self.assertEqual(r["args"]["authority"], "1" * 32)

    def test_core(self):
        self.assertEqual(decode(bytes([8]) + (5).to_bytes(8, "little"))["instruction"], "Burn")
        r = decode(bytes([12]) + (9).to_bytes(8, "little") + bytes([6]))
        self.assertEqual(r, {"instruction": "TransferChecked", "args": {"amount": 9, "decimals": 6}})

    def test_pausable(self):
        self.assertEqual(decode(bytes([44, 1]))["instruction"], "Pausable.Pause")

    def test_transfer_checked_with_fee(self):
        r = decode(parse_input("1a010065cd1d0000000005103bcd0000000000"))
        self.assertEqual(
            r,
            {
                "instruction": "TransferFee.TransferCheckedWithFee",
                "args": {"amount": 500000000, "decimals": 5, "fee": 13450000},
            },
        )

    def test_set_transfer_fee(self):
        r = decode(bytes([26, 5]) + (1000).to_bytes(2, "little") + (100_000_000).to_bytes(8, "little"))
        self.assertEqual(
            r,
            {
                "instruction": "TransferFee.SetTransferFee",
                "args": {"basis_points": 1000, "maximum_fee": 100000000},
            },
        )

    def test_transfer_fee_bad_length(self):
        with self.assertRaisesRegex(ValueError, "expected 19 bytes"):
            decode(bytes([26, 1]) + bytes(16))
        with self.assertRaisesRegex(ValueError, "expected 12 bytes"):
            decode(bytes([26, 5]) + bytes(9))

    def test_bad_length(self):
        with self.assertRaises(ValueError):
            decode(bytes([46, 1, 1]))
        with self.assertRaises(ValueError):
            decode(b"")
        with self.assertRaises(ValueError):
            decode(bytes([99]))

    def test_inputs(self):
        self.assertEqual(parse_input("0x2e01"), b"\x2e\x01")
        self.assertEqual(parse_input("LgE="), b"\x2e\x01")
        with self.assertRaises(ValueError):
            parse_input("not data!")

    def test_b58(self):
        self.assertEqual(b58encode(bytes([0, 0, 1])), "112")


if __name__ == "__main__":
    unittest.main()
