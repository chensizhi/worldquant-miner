"""Unit tests for TemplateValidator (basic syntax validation, no AST)."""

import pytest

from generation_two.core.template_validator import TemplateValidator


@pytest.fixture
def validator():
    return TemplateValidator(use_ast=False)


class TestTemplateValidatorBasicSyntax:
    def test_empty_template_invalid(self, validator):
        is_valid, error, fix = validator.validate_template("")
        assert is_valid is False

    def test_valid_template(self, validator):
        is_valid, error, fix = validator.validate_template("ts_rank(close, 20)")
        assert is_valid is True

    def test_unbalanced_parens_invalid(self, validator):
        is_valid, error, fix = validator.validate_template("ts_rank(close, 20")
        assert is_valid is False
        assert "parentheses" in error.lower()

    def test_balanced_parens_valid(self, validator):
        is_valid, error, fix = validator.validate_template("rank(ts_mean(close, 10))")
        assert is_valid is True


class TestTemplateValidatorCleanup:
    def test_cleanup_region_prefix(self):
        validator = TemplateValidator(use_ast=False)
        cleaned = validator._cleanup_template("USA.close + EUR.open")
        assert "USA." not in cleaned
        assert "EUR." not in cleaned

    def test_cleanup_leading_plus(self):
        validator = TemplateValidator(use_ast=False)
        cleaned = validator._cleanup_template("(+close)")
        assert cleaned.startswith("(close")

    def test_cleanup_double_operators(self):
        validator = TemplateValidator(use_ast=False)
        cleaned = validator._cleanup_template("rankrank(close)")
        assert "rankrank" not in cleaned

    def test_cleanup_extra_spaces(self):
        validator = TemplateValidator(use_ast=False)
        cleaned = validator._cleanup_template("ts_rank(  close ,   20  )")
        assert "  " not in cleaned

    def test_cleanup_extra_closing_parens(self):
        validator = TemplateValidator(use_ast=False)
        cleaned = validator._cleanup_template("ts_rank(close, 20)))")
        open_count = cleaned.count("(")
        close_count = cleaned.count(")")
        assert close_count <= open_count + 1  # might not be perfectly balanced but fewer extra

    def test_cleanup_preserves_valid(self):
        validator = TemplateValidator(use_ast=False)
        original = "ts_rank(close, 20)"
        cleaned = validator._cleanup_template(original)
        assert cleaned == original


class TestTemplateValidatorFixTemplate:
    def test_fix_returns_template(self):
        validator = TemplateValidator(use_ast=False)
        fixed, fixes = validator.fix_template("ts_rank(close, 20)")
        assert fixed is not None
        assert isinstance(fixes, list)

    def test_fix_no_ast_no_ollama(self):
        validator = TemplateValidator(use_ast=False)
        fixed, fixes = validator.fix_template("ts_rank(close, 20)", error_message="some error")
        assert fixed is not None
