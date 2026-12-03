import threading
import pytest
from werkzeug.serving import make_server

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from app import create_app
from app.extensions import db
from app.patterns.user_factory import UserFactory


@pytest.fixture(scope="function")
def live_server_url(tmp_path):
    """Start a live Flask server backed by an isolated temporary SQLite DB."""
    db_file = tmp_path / "selenium_e2e.db"
    app = create_app("testing")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file}"
    app.config["SERVER_NAME"] = None

    with app.app_context():
        db.create_all()
        student = UserFactory.create_student_teacher(
            name="E2E Student",
            email="student_e2e@fixtrack.edu",
            password="studentpassword123",
            department="CSE",
        )
        admin = UserFactory.create_admin(
            name="E2E Admin",
            email="admin_e2e@fixtrack.edu",
            password="adminpassword123",
            department="Admin Office",
        )
        db.session.add_all([student, admin])
        db.session.commit()

    server = make_server("127.0.0.1", 0, app)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}"

    server.shutdown()


@pytest.fixture(scope="function")
def driver():
    """Create a headless Chrome WebDriver instance."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")

    try:
        browser = webdriver.Chrome(options=options)
    except Exception as exc:
        pytest.skip(f"Headless Chrome unavailable: {exc}")

    browser.implicitly_wait(5)
    yield browser
    browser.quit()


def test_selenium_landing_and_login_flow(driver, live_server_url):
    """Verify landing page renders and student can sign in via browser UI."""
    driver.get(live_server_url)
    assert "FixTrack" in driver.title

    driver.get(f"{live_server_url}/auth/login")
    driver.find_element(By.ID, "email").send_keys("student_e2e@fixtrack.edu")
    driver.find_element(By.ID, "password").send_keys("studentpassword123")
    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    submit_btn.submit()

    WebDriverWait(driver, 10).until(EC.url_contains("/dashboard"))
    assert "E2E Student" in driver.page_source


def test_selenium_student_submit_issue_flow(driver, live_server_url):
    """Verify authenticated student can submit a campus issue through the UI."""
    driver.get(f"{live_server_url}/auth/login")
    driver.find_element(By.ID, "email").send_keys("student_e2e@fixtrack.edu")
    driver.find_element(By.ID, "password").send_keys("studentpassword123")
    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    submit_btn.submit()
    WebDriverWait(driver, 10).until(EC.url_contains("/dashboard"))

    driver.get(f"{live_server_url}/issues/new")
    driver.find_element(By.ID, "title").send_keys("Selenium E2E Broken Lab Fan")
    Select(driver.find_element(By.ID, "category")).select_by_visible_text("Electrical")
    Select(driver.find_element(By.ID, "priority")).select_by_visible_text("High")
    driver.find_element(By.ID, "building").send_keys("Academic Building 2")
    driver.find_element(By.ID, "location_details").send_keys("Room 304")
    driver.find_element(By.ID, "description").send_keys(
        "Ceiling fan near the whiteboard is not spinning at all."
    )
    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    submit_btn.submit()

    WebDriverWait(driver, 10).until(
        lambda d: "Selenium E2E Broken Lab Fan" in d.page_source
    )
    assert "Selenium E2E Broken Lab Fan" in driver.page_source
