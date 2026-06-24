"""Unit tests for ExpressionCompiler."""

import pytest

from generation_two.core.fast_expr_ast import ASTNode, FASTEXPRParser
from generation_two.core.expression_compiler import (
    CompilerStage,
    CompilationResult,
    ExpressionCompiler,
    IRNode,
    Token,
)


@pytest.fixture
def parser():
    p = FASTEXPRParser()
    p.add_operators([
        {"name": "ts_rank", "scope": ["REGULAR"]},
        {"name": "rank", "scope": ["REGULAR"]},
        {"name": "ts_mean", "scope": ["REGULAR"]},
    ])
    p.add_data_fields([
        {"id": "close", "type": "REGULAR"},
        {"id": "open", "type": "REGULAR"},
        {"id": "volume", "type": "REGULAR"},
    ])
    return p


@pytest.fixture
def compiler(parser):
    return ExpressionCompiler(parser)


class TestIRNode:
    def test_operator_call_to_expression(self):
        arg1 = IRNode(node_type="field_ref", field_id="close")
        arg2 = IRNode(node_type="literal", literal_value=20)
        node = IRNode(node_type="operator_call", operator="ts_rank", arguments=[arg1, arg2])
        assert node.to_expression() == "ts_rank(close, 20)"

    def test_field_ref_to_expression(self):
        node = IRNode(node_type="field_ref", field_id="volume")
        assert node.to_expression() == "volume"

    def test_literal_to_expression(self):
        node = IRNode(node_type="literal", literal_value=3.14)
        assert node.to_expression() == "3.14"

    def test_arithmetic_binary_to_expression(self):
        left = IRNode(node_type="field_ref", field_id="close")
        right = IRNode(node_type="field_ref", field_id="open")
        node = IRNode(node_type="arithmetic", arithmetic_op="+", left=left, right=right)
        assert node.to_expression() == "(close + open)"

    def test_arithmetic_unary_to_expression(self):
        child = IRNode(node_type="field_ref", field_id="close")
        node = IRNode(node_type="arithmetic", arithmetic_op="-", left=child)
        assert node.to_expression() == "(-close)"

    def test_unknown_node_empty(self):
        node = IRNode(node_type="unknown")
        assert node.to_expression() == ""


class TestExpressionCompiler:
    def test_compile_simple_function(self, compiler):
        result = compiler.compile("ts_rank(close, 20)")
        assert result.ast is not None
        assert result.ir is not None
        assert result.final_expression is not None
        assert result.success is True
        assert result.stage_reached in (CompilerStage.CODE_GEN, CompilerStage.OPTIMIZATION)

    def test_compile_field(self, compiler):
        result = compiler.compile("close")
        assert result.ast is not None
        assert result.ast.node_type == "field"

    def test_compile_empty_fails(self, compiler):
        result = compiler.compile("")
        assert result.success is False
        assert len(result.errors) > 0

    def test_compile_unbalanced_parens(self, compiler):
        result = compiler.compile("ts_rank(close, 20")
        assert result.success is False

    def test_compile_with_optimization(self, compiler):
        result = compiler.compile("ts_rank(close, 20)", optimize=True)
        assert result.ast is not None
        if result.success:
            assert result.stage_reached == CompilerStage.OPTIMIZATION

    def test_lexical_analysis_tokens(self, compiler):
        tokens = compiler._lexical_analysis("ts_rank(close, 20)")
        assert len(tokens) > 0
        types = [t.token_type for t in tokens]
        assert "PAREN" in types

    def test_lexical_analysis_arithmetic(self, compiler):
        tokens = compiler._lexical_analysis("close + open")
        arith_tokens = [t for t in tokens if t.token_type == "ARITHMETIC"]
        assert len(arith_tokens) == 1
        assert arith_tokens[0].value == "+"

    def test_lexical_analysis_multi_char_operators(self, compiler):
        tokens = compiler._lexical_analysis("a >= b")
        arith_tokens = [t for t in tokens if t.token_type == "ARITHMETIC"]
        assert any(t.value == ">=" for t in arith_tokens)

    def test_count_operators(self, parser, compiler):
        ast, _ = parser.parse("rank(ts_mean(close, 10))")
        if ast:
            count = compiler._count_operators(ast)
            assert count == 2

    def test_count_fields(self, parser, compiler):
        ast, _ = parser.parse("ts_rank(close, 20)")
        if ast:
            count = compiler._count_fields(ast)
            assert count >= 1

    def test_calculate_complexity(self, parser, compiler):
        ast, _ = parser.parse("rank(ts_mean(close, 10))")
        if ast:
            complexity = compiler._calculate_complexity(ast)
            assert complexity >= 2

    def test_evaluate_valid(self, compiler):
        result = compiler.compile("ts_rank(close, 20)")
        assert result.ast is not None

    def test_evaluate_invalid(self, compiler):
        val = compiler.evaluate("")
        assert val is None

    def test_metadata_in_result(self, compiler):
        result = compiler.compile("rank(close)")
        if result.success and result.metadata:
            assert "operator_count" in result.metadata
            assert "field_count" in result.metadata
            assert "complexity" in result.metadata

    def test_generate_ir_literal_int(self, compiler):
        ast = ASTNode(node_type="literal", value="42")
        ir = compiler._generate_ir(ast)
        assert ir.node_type == "literal"
        assert ir.literal_value == 42

    def test_generate_ir_literal_float(self, compiler):
        ast = ASTNode(node_type="literal", value="3.14")
        ir = compiler._generate_ir(ast)
        assert ir.node_type == "literal"
        assert ir.literal_value == pytest.approx(3.14)
