import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

# Crear carpeta de capturas si no existe
if not os.path.exists("screenshots"):
    os.makedirs("screenshots")


@pytest.fixture
def browser(request):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.get("http://localhost:5000")

    yield driver

    test_name = request.node.name
    screenshot_path = f"screenshots/{test_name}.png"
    driver.save_screenshot(screenshot_path)
    driver.quit()


def login(browser, username, password):
    wait = WebDriverWait(browser, 5)
    wait.until(EC.presence_of_element_located((By.NAME, "username")))

    browser.find_element(By.NAME, "username").clear()
    browser.find_element(By.NAME, "username").send_keys(username)

    browser.find_element(By.NAME, "password").clear()
    browser.find_element(By.NAME, "password").send_keys(password)

    browser.find_element(By.TAG_NAME, "button").click()


def test_login_success(browser):
    login(browser, "admin", "admin")

    WebDriverWait(browser, 5).until(
        EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Gestión de Usuarios')]"))
    )


def test_login_fail(browser):
    login(browser, "wrong", "wrong")
    time.sleep(1)
    assert "Gestión de Usuarios" not in browser.page_source


def test_add_user(browser):
    login(browser, "admin", "admin")

    wait = WebDriverWait(browser, 5)

    wait.until(EC.presence_of_element_located((By.NAME, "name")))

    browser.find_element(By.NAME, "name").send_keys("Yoskal Garcia Contreras")
    browser.find_element(By.NAME, "email").send_keys("yocontreras02@gmail.com")
    browser.find_element(By.NAME, "phone").send_keys("8099970351")

    browser.find_element(By.XPATH, "//form[@action='/add']//button").click()

    # Buscar el correo dentro de la lista de usuarios
    WebDriverWait(browser, 5).until(
        EC.presence_of_element_located(
            (By.XPATH, "//ul[contains(@class,'list-group')]//*[contains(text(),'antoniogomera12@gmail.com')]")
        )
    )


def test_edit_user(browser):
    login(browser, "admin", "admin")
    wait = WebDriverWait(browser, 5)

    # Verificar si existe un usuario
    if "juan@example.com" not in browser.page_source:
        wait.until(EC.presence_of_element_located((By.NAME, "name")))
        browser.find_element(By.NAME, "name").send_keys("Juan")
        browser.find_element(By.NAME, "email").send_keys("juan@example.com")
        browser.find_element(By.NAME, "phone").send_keys("8091234567")
        browser.find_element(By.XPATH, "//form[@action='/add']//button").click()

        WebDriverWait(browser, 5).until(
            EC.presence_of_element_located(
                (By.XPATH, "//li//*[contains(text(),'juan@example.com')]")
            )
        )

    # Formulario de editar: tomar el PRIMERO
    edit_form = browser.find_elements(By.XPATH, "//form[contains(@action,'/edit/')]")[0]

    name_field = edit_form.find_element(By.NAME, "name")
    name_field.clear()
    name_field.send_keys("Juan Editado")

    update_btn = edit_form.find_element(By.TAG_NAME, "button")

    wait.until(EC.element_to_be_clickable(update_btn))
    update_btn.click()

    WebDriverWait(browser, 5).until(
        EC.presence_of_element_located(
            (By.XPATH, "//*[contains(text(),'Juan Editado')]")
        )
    )


def test_delete_user(browser):
    login(browser, "admin", "admin")
    wait = WebDriverWait(browser, 5)

    # Crear usuario si no existe
    if "Juan Editado" not in browser.page_source:
        browser.find_element(By.NAME, "name").send_keys("Juan Editado")
        browser.find_element(By.NAME, "email").send_keys("juaneditado@example.com")
        browser.find_element(By.NAME, "phone").send_keys("8091234567")
        browser.find_element(By.XPATH, "//form[@action='/add']//button").click()
        time.sleep(1)

    # BOTÓN DE BORRAR: es un botón rojo con emoji 🗑️
    delete_buttons = browser.find_elements(By.XPATH, "//a[contains(@class,'btn-danger')]")

    assert delete_buttons, "NO SE ENCONTRÓ EL BOTÓN DE BORRAR (emoji 🗑️)"

    delete_buttons[0].click()

    time.sleep(1)

    assert "Juan Editado" not in browser.page_source
