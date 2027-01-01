import unittest

from tools.collect_ipverse_snapshot import PRODUCTS, git_blob_sha, parse_git_tree, validate_as_json, validate_json_product, validate_text_prefixes


class TestIpverseSnapshotHelpers(unittest.TestCase):
    def test_all_four_products_have_fixed_commits(self):
        self.assertEqual(len(PRODUCTS), 4)
        for spec in PRODUCTS.values():
            self.assertRegex(spec["commit"], r"^[0-9a-f]{40}$")

    def test_git_blob_sha_matches_git_object_hash(self):
        self.assertEqual(git_blob_sha(b"hello"), "b6fc4c620b67d95f953a5c1c1230aaab5db5a1b0")

    def test_git_tree_nul_delimited_blob_paths(self):
        blob = "0123456789abcdef0123456789abcdef01234567"
        raw = f"100644 blob {blob}".encode() + bytes([9]) + b"data/example.json" + bytes([0])
        self.assertEqual(parse_git_tree(raw), {"data/example.json": blob})

    def test_ipv4_plaintext_with_comments(self):
        data = b"# AS1234 IPv4\n\n192.0.2.0/24\n198.51.100.0/24\n"
        self.assertEqual(validate_text_prefixes(data, "ipv4-aggregated.txt"), 2)

    def test_ipv6_plaintext(self):
        self.assertEqual(validate_text_prefixes(b"# IPv6\n2001:db8::/32\n", "ipv6-aggregated.txt"), 1)

    def test_plaintext_rejects_wrong_family(self):
        with self.assertRaises(ValueError):
            validate_text_prefixes(b"2001:db8::/32\n", "ipv4-aggregated.txt")

    def test_plaintext_rejects_noncanonical_network(self):
        with self.assertRaises(ValueError):
            validate_text_prefixes(b"192.0.2.1/24\n", "ipv4-aggregated.txt")

    def test_as_prefix_record_allows_missing_optional_metadata_with_warning(self):
        data = b'{"asn":1234,"metadata":{},"prefixes":{"ipv4":["192.0.2.0/24"],"ipv6":[]}}'
        count, warnings = validate_json_product("as-ip-blocks", data)
        self.assertEqual(count, 1)
        self.assertTrue(warnings)

    def test_as_prefix_record_rejects_invalid_prefixes(self):
        data = b'{"asn":1234,"metadata":null,"prefixes":{"ipv4":["192.0.2.1/24"],"ipv6":[]}}'
        with self.assertRaises(ValueError):
            validate_json_product("as-ip-blocks", data)

    def test_as_json_checks_duplicate_asn(self):
        data = b'[{"asn":1,"metadata":{"handle":"A","description":"Alpha"}},{"asn":1,"metadata":{"handle":"B","description":"Beta"}}]'
        with self.assertRaises(ValueError):
            validate_as_json(data)


if __name__ == "__main__":
    unittest.main()
