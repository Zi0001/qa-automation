"""
Глобальные фикстуры для всех тестов.
Автоматически подгружаются pytest, импорт не нужен.
"""

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Это функция, которая подготавливает окружение для теста (данные, подключение к БД, браузер) и, опционально, убирает его после.
# scope="session" — создал один раз, использовал во всех тестах (подходит для конфига).
# scope="function" — создал перед каждым тестом, удалил после (подходит для данных, чтобы тесты не влияли друг на друга).


@pytest.fixture(scope="session")
def app_config():
    """
    Конфигурация приложения: базовые урлы, таймауты и т.д.
    scope="session" — создаётся один раз на всю сессию тестов.
    """
    return {
        "base_url": "https://www.saucedemo.com",
        "timeout": 15,
        "browser": "chrome"
    }


@pytest.fixture
def standard_user():
    """Тестовый пользователь с валидными данными (из документации SauceDemo)"""
    return {
        "username": "standard_user",
        "password": "secret_sauce",
        "expected_product": "Sauce Labs Backpack"
    }


@pytest.fixture
def locked_out_user():
    """Пользователь для негативных тестов (заблокирован)"""
    return {
        "username": "locked_out_user",
        "password": "secret_sauce",
        "expected_error": "Epic sadface: Sorry, this user has been locked out."
    }


@pytest.fixture(scope="function")
def driver(app_config, request):
    """
    Фикстура для инициализации браузера.
    """
    options = Options()
    # Запускает браузер в развернутом на весь экран окне.
    options.add_argument("--start-maximized")
    # Отключает использование графического процессора.
    options.add_argument("--disable-gpu")
    # options.add_argument("--headless=new")  # Раскомментируй для headless

    # Автоматическое скачивание и настройка совместимости версии ChromeFriver.
    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=options
    )

    # Устанавливает глобальное неявное ожидание:
    # драйвер будет автоматически ждать
    # появления элементов в DOM указанное время
    # перед выбросом исключения NoSuchElementException.
    driver.implicitly_wait(app_config["timeout"])
    # Открывает браузер и переходит по базовому URL
    # из конфигурации, начиная сессию тестирования на нужной странице.
    driver.get(app_config["base_url"])

    yield driver  # ← Тест выполняется здесь

    # Теардаун: закрываем браузер
    driver.quit()


# Хелперы для часто используемых действий
@pytest.fixture
def wait(driver, app_config):
    """Фикстура для явных ожиданий"""
    return WebDriverWait(driver, timeout=app_config["timeout"])