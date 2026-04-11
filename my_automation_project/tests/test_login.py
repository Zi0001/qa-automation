"""
Тесты страницы логина на saucedemo.com.
Применяем техники тест-дизайна: классы эквивалентности, граничные значения.
"""

import pytest
# Для потска элементов
from selenium.webdriver.common.by import By
# Для явных ожиданий, позволяет ждать конкретных условий
from selenium.webdriver.support.ui import WebDriverWait
# Набор услойи (например видимость элемента)
from selenium.webdriver.support import expected_conditions as EC  # ← ДОБАВИТЬ ЭТУ СТРОКУ
# Импортируется исключение, возникающее, если не уложится в тайимаут
from selenium.common.exceptions import TimeoutException


# позволяет запускать только критически важные проверки для быстрой оценки работоспособности системы.
@pytest.mark.smoke
def test_login_with_valid_credentials(driver, standard_user, wait):
    """
    Проверяет успешный вход с валидными данными.

    Given: пользователь на странице логина
    When: вводит корректный логин и пароль
    Then: попадает на страницу товаров
    """
    # Arrange: страница уже открыта фикстурой driver

    # Act: заполняем форму
     # Находит поле логина по ID и вводит имя пользователя из словаря конфигурации.
    driver.find_element(By.ID, "user-name").send_keys(standard_user["username"])
    driver.find_element(By.ID, "password").send_keys(standard_user["password"])
    # Находит кнопку входа по ID и имитирует клик для отправки формы авторизации.
    driver.find_element(By.ID, "login-button").click()

    # Assert: проверяем успешный вход
    # Явно ожидает появления элемента с классом "title"
    # в DOM-дереве, гарантируя, что страница после логина
    # успела загрузиться.
    # Проверяем, что на странице отображается заголовок "Products"
    page_title = wait.until(
        EC.presence_of_element_located((By.CLASS_NAME, "title")),
        message="Page title element did not appear after login"
    )
    assert page_title.text == "Products", f"Expected page title 'Products', got '{page_title.text}'"

    # Бонус: проверяем, что ожидаемый товар отображается
    assert standard_user["expected_product"] in driver.page_source, (
        f"Expected product '{standard_user['expected_product']}' not found on page"
    )


# Позволяет запустить один и тот же тест несколько раз
# с разными набором входных данных (аргументов), избегая дублирования кода.
@pytest.mark.parametrize("username, password, expected_error", [
    ("locked_out_user", "secret_sauce", "Epic sadface: Sorry, this user has been locked out."),
    ("standard_user", "wrong_password", "Epic sadface: Username and password do not match any user in this service"),
    ("", "secret_sauce", "Epic sadface: Username is required"),
    ("standard_user", "", "Epic sadface: Password is required"),
    # ("a" * 256, "secret_sauce", "..."),  # ← Убираем: SauceDemo не валидирует длину логина
], ids=["locked_user", "wrong_password", "empty_username", "empty_password"])
def test_login_with_invalid_data(driver, username, password, expected_error, wait):
    """
    Проверяет обработку невалидных данных при логине.

    Применяем: классы эквивалентности (пустые значения, неверные данные) 
    и граничные значения (очень длинные строки).
    """
    # Act: вводим данные и пытаемся войти
    driver.find_element(By.ID, "user-name").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()

    # Assert: проверяем, что появилась ошибка
    error_message = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".error-message-container")),
        message="Error message did not appear after invalid login attempt"
    )

    # Проверяем текст ошибки (с небольшим допуском на регистр/пробелы)
    assert expected_error.lower() in error_message.text.lower(), (
        f"Expected error '{expected_error}', but got: '{error_message.text}'"
    )

    # Убеждаемся, что мы НЕ перешли на страницу товаров
    assert "Products" not in driver.title, "Should not redirect to products page on login error"
    