from django.test import SimpleTestCase
from analytics.utils import extract_clean_symbol, generate_trade_id


class ExtractCleanSymbolTests(SimpleTestCase):
    """Tests for extract_clean_symbol function."""

    def test_dict_with_symbol_key_returns_symbol_value(self):
        """Dict with 'symbol' key should return the symbol value."""
        result = extract_clean_symbol({'symbol': 'AAPL', 'id': '123'})
        self.assertEqual(result, 'AAPL')

    def test_dict_without_symbol_key_returns_unknown(self):
        """Dict without 'symbol' key should return 'UNKNOWN'."""
        result = extract_clean_symbol({'id': '123', 'name': 'Test'})
        self.assertEqual(result, 'UNKNOWN')

    def test_string_input_returns_same_string(self):
        """String input should return the same string."""
        result = extract_clean_symbol('EURUSD')
        self.assertEqual(result, 'EURUSD')

    def test_none_input_returns_unknown(self):
        """None input should return 'UNKNOWN'."""
        result = extract_clean_symbol(None)
        self.assertEqual(result, 'UNKNOWN')

    def test_int_input_returns_unknown(self):
        """Integer input should return 'UNKNOWN'."""
        result = extract_clean_symbol(12345)
        self.assertEqual(result, 'UNKNOWN')

    def test_list_input_returns_unknown(self):
        """List input should return 'UNKNOWN'."""
        result = extract_clean_symbol(['AAPL', 'GOOG'])
        self.assertEqual(result, 'UNKNOWN')

    def test_empty_dict_returns_unknown(self):
        """Empty dict should return 'UNKNOWN'."""
        result = extract_clean_symbol({})
        self.assertEqual(result, 'UNKNOWN')


class GenerateTradeIdTests(SimpleTestCase):
    """Tests for generate_trade_id function."""

    def test_trade_data_with_valid_id_returns_str_id(self):
        """Trade data with valid 'id' should return str(id)."""
        result = generate_trade_id({'id': 'order123'})
        self.assertEqual(result, 'order123')

    def test_trade_data_with_int_id_returns_str_id(self):
        """Trade data with integer 'id' should return str(id)."""
        result = generate_trade_id({'id': 456})
        self.assertEqual(result, '456')

    def test_trade_data_without_id_but_with_symbol_time_price_units_returns_hash(self):
        """Trade data without 'id' but with symbol/time/price/units should return deterministic MD5 hex."""
        trade_data = {
            'symbol': 'AAPL',
            'time_executed': '2024-01-15T10:30:00Z',
            'execution_price': 150.25,
            'filled_quantity': 100
        }
        result = generate_trade_id(trade_data)
        # MD5 hex digest is 32 characters
        self.assertEqual(len(result), 32)
        self.assertIsInstance(result, str)

    def test_identical_inputs_produce_identical_hashes(self):
        """Identical inputs should produce identical hashes."""
        trade_data = {
            'symbol': 'GOOG',
            'time_executed': '2024-02-20T14:00:00Z',
            'execution_price': 2800.00,
            'filled_quantity': 50
        }
        result1 = generate_trade_id(trade_data)
        result2 = generate_trade_id(trade_data)
        self.assertEqual(result1, result2)

    def test_different_inputs_produce_different_hashes(self):
        """Different inputs should produce different hashes."""
        trade_data1 = {
            'symbol': 'AAPL',
            'time_executed': '2024-01-15T10:30:00Z',
            'execution_price': 150.25,
            'filled_quantity': 100
        }
        trade_data2 = {
            'symbol': 'GOOG',
            'time_executed': '2024-01-15T10:30:00Z',
            'execution_price': 150.25,
            'filled_quantity': 100
        }
        result1 = generate_trade_id(trade_data1)
        result2 = generate_trade_id(trade_data2)
        self.assertNotEqual(result1, result2)

    def test_missing_or_none_fields_produce_stable_fallback_hash(self):
        """Missing or None fields should produce a stable fallback hash."""
        trade_data = {
            'symbol': None,
            'time_executed': None,
            'execution_price': None,
            'filled_quantity': None
        }
        result = generate_trade_id(trade_data)
        # Should still return a valid MD5 hex digest
        self.assertEqual(len(result), 32)
        self.assertIsInstance(result, str)

    def test_empty_dict_handled_gracefully(self):
        """Empty dict should be handled gracefully."""
        result = generate_trade_id({})
        # Should return a valid MD5 hex digest
        self.assertEqual(len(result), 32)
        self.assertIsInstance(result, str)

    def test_none_input_handled_gracefully(self):
        """None input should be handled gracefully."""
        result = generate_trade_id(None)
        # Should return a valid MD5 hex digest
        self.assertEqual(len(result), 32)
        self.assertIsInstance(result, str)
