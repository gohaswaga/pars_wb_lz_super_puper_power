from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import csv, time, random, os
from datetime import datetime


def log_action(funcname):
    file_exists = os.path.isfile('user_actions.csv')
    
    with open('user_actions.csv', 'a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        
        if not file_exists:
            writer.writerow(['Unick_ID', 'Funcion_name', 'Date', 'Time'])
        
        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")
        
        if file_exists:
            with open('user_actions.csv', 'r', encoding='utf-8') as f:
                row_count = sum(1 for row in f) - 1
        else:
            row_count = 0
        
        writer.writerow([row_count + 1, funcname, date, time])

def get_number_of_pages():
    log_action("get_number_of_pages")
    while True:
        try:
            return int(input("Введите количество страниц для парсинга: "))
        except ValueError:
            print("Пожалуйста, введите целое число.")

def create_driver():
    log_action("get_number_of_pages")
    chrome_version = random.randint(110, 140)
    windows_version = random.choice([10, 11])
    options = Options()
    options.add_argument(f"user-agent=Mozilla/5.0 (Windows NT {windows_version}.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_version}.0.0.0 Safari/537.36")
    return webdriver.Chrome(options=options)

def get_links_from_page(driver, url):
    log_action("get_number_of_pages")
    try:
        driver.get(url)
        WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.CLASS_NAME, 'product-card__link')))
        elements = driver.find_elements(By.CLASS_NAME, 'product-card__link')
        links = {
            el.get_attribute('href')
            for el in elements if el.get_attribute('href')
        }
         
        return links
    except Exception as e:
        print(f"Не удалось загрузить {url}: {e}")
        return set()

def save_links_to_csv(filename, links):
    log_action("save_links_to_csv")
    with open(filename, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        for link in links:
            writer.writerow([link])
    print(f"Ссылки сохранены в файл: {filename}")

def collect_links():
    log_action("collect_links")
    number_of_pages = get_number_of_pages()
    all_links = set()

    for page in range(1, number_of_pages + 1):
        url = f"https://www.wildberries.by/catalog/0/search.aspx?page={page}&sort=popular&search=case+iphone+15+pro"
        driver = create_driver()
        print(f"Страница {page}: {url}")
        page_links = get_links_from_page(driver, url)
        all_links.update(page_links)
        print(f"Найдено ссылок: {len(page_links)}")
        driver.quit()
        time.sleep(random.uniform(1.5, 3.5))

    save_links_to_csv("clean_links.csv", all_links)
    print(f"Сохранено карточек товаров: {len(all_links)}")

def get_characteristics():
    log_action("get_characteristics")
    if not os.path.exists("clean_links.csv"):
        print("Файл 'clean_links.csv' не найден.")
        return

    with open("clean_links.csv", 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        links = [row[0] for row in reader if row]

    driver = create_driver()

    with open("super_power_wb_card.csv", 'w', newline='', encoding='utf-8') as out:
        writer = csv.writer(out)
        writer.writerow(['Number', 'Name', 'Price', 'Articul', 'Link']) 

        for idx, link in enumerate(links, start=1):
            try:
                driver.get(link)
                time.sleep(3)
                try:
                    name = driver.find_element(By.XPATH, '/html/body/div[2]/main/div[2]/div[1]/div/div[2]/div/div[2]/div[2]/div[3]/div/div[3]/h3').text
                except:
                    name = 'none'
                    print(name)
                try:
                    price = driver.find_element(By.XPATH, '/html/body/div[2]/main/div[2]/div[1]/div/div[2]/div/div[2]/div[2]/div[1]/div[1]/div/div/div/div/div/div/span[1]/ins').text
                except:
                    price = 'none'
                    
                super_puper_articul_power_229 = link.replace("https://www.wildberries.by/catalog/","").replace("/detail.aspx", "")
                writer.writerow([idx, name, price, super_puper_articul_power_229, link])
                print(f"[{idx}/{len(links)}] {link}")
            except Exception as e:
                print(f"[{idx}/{len(links)}] Ошибка: {link} — {e.__class__.__name__}")
            time.sleep(random.uniform(1.5, 3.0))

    driver.quit()
    print("Данные сохранены в super_power_wb_card.csv")

if __name__ == "__main__":
    collect_links()
    get_characteristics()
