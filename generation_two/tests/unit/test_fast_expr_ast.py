"""Unit tests for FASTEXPRParser and ASTNode."""

import pytest

from generation_two.core.fast_expr_ast import ASTNode, FASTEXPRParser


class TestASTNode:
    def test_literal_to_string(self):
        node = ASTNode(node_type="literal", value="42")
        assert node.to_string() == "42"

    def test_field_to_string(self):
        node = ASTNode(node_type="field", value="close")
        assert node.to_string() == "close"

    def test_function_to_string(self):
        arg1 = ASTNode(node_type="field", value="close")
        arg2 = ASTNode(node_type="literal", value="20")
        node = ASTNode(node_type="function", value="ts_rank", children=[arg1, arg2])
        assert node.to_string() == "ts_rank(close, 20)"

    def test_arithmetic_binary_to_string(self):
        left = ASTNode(node_type="field", value="close")
        right = ASTNode(node_type="field", value="open")
        node = ASTNode(node_type="arithmetic", value="+", children=[left, right])
        assert node.to_string() == "(close + open)"

    def test_arithmetic_unary_to_string(self):
        child = ASTNode(node_type="field", value="close")
        node = ASTNode(node_type="arithmetic", value="-", children=[child])
        assert node.to_string() == "(- close)"


class TestFASTEXPRParser:
    def make_parser(self, operators=None, data_fields=None):
        return FASTEXPRParser(operators=operators, data_fields=data_fields)

    def test_empty_template(self):
        parser = self.make_parser()
        ast, errors = parser.parse("")
        assert ast is None
        assert len(errors) > 0
        assert errors[0].error_type == "invalid_syntax"

    def test_balanced_parentheses_ok(self):
        parser = self.make_parser()
        errors = parser._check_balanced_parentheses("ts_rank(close, 20)")
        assert len(errors) == 0

    def test_unbalanced_opening_paren(self):
        parser = self.make_parser()
        errors = parser._check_balanced_parentheses("ts_rank(close, 20")
        assert len(errors) == 1
        assert errors[0].error_type == "unbalanced_parens"

    def test_unbalanced_closing_paren(self):
        parser = self.make_parser()
        errors = parser._check_balanced_parentheses("close)")
        assert len(errors) == 1
        assert errors[0].error_type == "unbalanced_parens"

    def test_parse_function_call(self):
        parser = self.make_parser()
        ast, errors = parser.parse("ts_rank(close, 20)")
        assert ast is not None
        assert ast.node_type == "function"
        assert ast.value == "ts_rank"
        assert len(ast.children) == 2

    def test_parse_field(self):
        parser = self.make_parser()
        ast, errors = parser.parse("close")
        assert ast is not None
        assert ast.node_type == "field"
        assert ast.value == "close"

    def test_parse_literal(self):
        parser = self.make_parser()
        ast, errors = parser.parse("42")
        assert ast is not None
        assert ast.node_type == "literal"
        assert ast.value == "42"

    def test_parse_nested_function(self):
        parser = self.make_parser()
        ast, errors = parser.parse("rank(ts_mean(close, 10))")
        assert ast is not None
        assert ast.node_type == "function"
        assert ast.value == "rank"
        assert len(ast.children) == 1
        inner = ast.children[0]
        assert inner.node_type == "function"
        assert inner.value == "ts_mean"

    def test_add_operators(self):
        parser = self.make_parser()
        parser.add_operators([
            {"name": "ts_rank", "scope": ["REGULAR"]},
            {"name": "vec_sum", "scope": ["VECTOR"]},
        ])
        assert "ts_rank" in parser.operators
        assert "vec_sum" in parser.vec_operators
        assert "REGULAR" in parser.operator_scopes["ts_rank"]

    def test_add_data_fields(self):
        parser = self.make_parser()
        parser.add_data_fields([
            {"id": "close", "type": "REGULAR"},
            {"id": "volume_matrix", "type": "MATRIX"},
        ])
        assert "close" in parser.data_fields
        assert parser.field_types["close"] == "REGULAR"
        assert parser.field_types["volume_matrix"] == "MATRIX"

    def test_validate_unknown_operator(self):
        operators = [{"name": "ts_rank", "scope": ["REGULAR"]}]
        parser = self.make_parser(operators=operators)
        ast, errors = parser.parse("unknown_op(close)")
        assert any(e.error_type == "invalid_operator" for e in errors)

    def test_validate_type_mismatch(self):
        operators = [{"name": "vec_sum", "scope": ["VECTOR"]}]
        data_fields = [{"id": "close", "type": "REGULAR"}]
        parser = self.make_parser(operators=operators, data_fields=data_fields)
        ast, errors = parser.parse("vec_sum(close)")
        assert any(e.error_type == "type_mismatch" for e in errors)

    def test_validate_compatible_types(self):
        operators = [{"name": "ts_rank", "scope": ["REGULAR"]}]
        data_fields = [{"id": "close", "type": "REGULAR"}]
        parser = self.make_parser(operators=operators, data_fields=data_fields)
        ast, errors = parser.parse("ts_rank(close, 20)")
        type_errors = [e for e in errors if e.error_type == "type_mismatch"]
        assert len(type_errors) == 0
