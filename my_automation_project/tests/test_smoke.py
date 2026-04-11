"""
Smoke-тесты для быстрой проверки базовой функциональности.
Запускаются перед каждым деплоем.
"""
import sys

from conftest import standard_user


def test_python_version():
    """Проверяем, что интерпретатор работает корректно"""
    # Проверяем, что версия Python >= 3.9 (наша минимальная)
    assert sys.version_info >= (3, 9), f"Python 3.9+ required, got {sys.version}"


def test_simple_math():
    """Демонстрация: как выглядит успешный и падающий ассерт"""
    # Успешный ассерт
    assert 2 + 2 == 4

    # Попробуй раскомментировать ниже — и увидишь, как падает тест
    # assert 2 + 2 == 5, "Математика сломалась! Срочно зови разработчика!"


def test_sample_user_has_required_fields(standard_user):
    assert "username" in standard_user
    assert "password" in standard_user