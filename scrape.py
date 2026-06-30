import time
from typing import List, Dict, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException, StaleElementReferenceException
from selenium.webdriver.remote.webdriver import WebDriver
from webdriver_manager.chrome import ChromeDriverManager


def initialize_drive() -> WebDriver: 
    """Initialize the Chrome WebDriver dengan optimasi Headless"""
    options: Options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    options.add_argument('--disable-blink-features=AutomationControlled')

    driver: WebDriver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def close_popup_and_get_beauties(driver: WebDriver) -> Tuple[List[str], List[str]]:
    URL: str = 'https://femaledaily.com/'
    
    list_beauties: List[str] = []
    list_beauties_href: List[str] = []

    try:
        driver.get(URL)

        wait = WebDriverWait(driver, 5)

        try:
            
            selector_button = (By.XPATH, "//div[contains(@class, 'close')]")
            button_close = wait.until(EC.element_to_be_clickable(selector_button))
            
            driver.execute_script("arguments[0].click();", button_close)

        except Exception:
            print("Popup tidak muncul atau gagal ditutup, lanjut mencari beauties...")

        selector_category = (By.XPATH, "//a[contains(@class, 'categories-card')]")
        get_category = wait.until(EC.presence_of_all_elements_located(selector_category))

        for element in get_category:
            try:
                nama_kategori = element.text.strip()
                link_kategori = element.get_attribute('href')

                if nama_kategori and link_kategori:
                    list_beauties.append(nama_kategori) 
                    list_beauties_href.append(link_kategori)

            except NoSuchElementException:
                print(f"Tidak menemukan element")
                continue

        return list_beauties, list_beauties_href

    except TimeoutException as e:
        print(f"Timeout: Elemen tidak ditemukan dalam waktu yang ditentukan. {e}")
        return list_beauties, list_beauties_href
    
    except WebDriverException as e:
        print(f"Terdapat error pada WebDriver. {e}")
        return list_beauties, list_beauties_href

    except Exception as e:
        print(f"Gagal mengambil data dari Female Daily: {e}")
        return list_beauties, list_beauties_href

def get_categories(driver: WebDriver, list_beauties_href: List[str], target_index: int) -> Tuple[List[str], List[str]]:
    list_categories: List[str] = []
    list_categories_href: List[str] = []
    
    if not list_beauties_href:
        return list_categories, list_categories_href
    
    if target_index is not None:
        if 0 <= target_index < len(list_beauties_href):
            links_to_process = [list_beauties_href[target_index]]
        else:
            return list_categories, list_categories_href
    else:
        links_to_process = list_beauties_href
    
    for link in links_to_process:
        target_url: str = link
        driver.get(target_url)

    try:
        wait = WebDriverWait(driver, 5) 
        landing_list_category = (By.XPATH, "//div[contains(@class, 'category-landing-list')]")
        list_col_category = wait.until(EC.presence_of_all_elements_located(landing_list_category))

        for column in list_col_category:
            selector = column.find_elements(By.CLASS_NAME, 'category-landing-column')

            for select_categories in selector:
                categories = select_categories.find_elements(By.XPATH, ".//a[contains(@class, 'category-landing-text')]")

                for category in categories:
                    try:
                        nama_kategori = category.text.strip()
                        link_kategori = category.get_attribute('href')

                        if nama_kategori.lower() != 'see more' and link_kategori:
                            list_categories.append(nama_kategori)
                            list_categories_href.append(link_kategori)

                    except StaleElementReferenceException:
                        continue

    except TimeoutException:
        print(f"Timeout: Tidak menemukan element pada link: {target_url}\n")
    
    return list_categories, list_categories_href
            
def get_products(driver: WebDriver, list_categories_href: List) -> Tuple[List[str], List[str]]:
    list_products: List[Dict[str, str]] = []
    list_products_href: List[str] = []

    if not list_categories_href:
        return list_products, list_products_href

    for link in list_categories_href:
        target_url = link
        
        try:
            driver.get(target_url)

            while True:
                try:
                    load_more_button = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((
                        By.XPATH,
                        "//button[contains(@class, 'btn-load-more')]")))
                    
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", load_more_button)
                    time.sleep(1)

                    driver.execute_script("arguments[0].click()", load_more_button)
                    time.sleep(2)
                
                except TimeoutException:
                    break
                except Exception as e:
                    break

            wait = WebDriverWait(driver, 5)
            selector_product_list = (By.CLASS_NAME, "product-brand")
            list_col_product = wait.until(EC.presence_of_all_elements_located(selector_product_list))
            
            for list_product in list_col_product:
                try:
                    nama_produk = list_product.find_element(
                        By.XPATH, 
                        ".//p[contains(@class, 'fd-body-md-regular')]").text.strip()
                    
                    merk_produk = list_product.find_element(
                        By.XPATH, 
                        ".//p[contains(@class, 'fd-body-md-bold')]").text.strip()
                    
                    rating = list_product.find_element(
                        By.XPATH,
                        ".//span[contains(@class, 'fd-body-sm-regular')]").text.strip()
                    
                    total_reviews = list_product.find_element(
                        By.XPATH,
                        ".//span[contains(@class, 'fd-body-sm-regular grey')]").text.strip().replace('(', '').replace(')','')
                    
                    link_produk = list_product.get_attribute('href')

                    if not link_produk:
                        link_produk = list_product.find_element(By.XPATH, './/a').get_attribute('href')

                    list_products.append({
                        'nama_produk': nama_produk,
                        'merk_produk': merk_produk,
                        'rating': rating,
                        'total_reviews': total_reviews,
                        'kategori_url': target_url
                    })

                    list_products_href.append(link_produk)
                    
                except NoSuchElementException:
                    continue
                except StaleElementReferenceException:
                    continue

        except TimeoutException:
            print(f"Timeout: Produk tidak ditemukan dalam waktu yang ditentukan untuk {target_url}")
            continue
    
    for i, product_url in enumerate(list_products_href):
        driver.get(product_url)
        time.sleep(3)
        prices = driver.find_element(By.CLASS_NAME, 'product-price')
        product_price = prices[0].text if prices else "Price not available"
        list_products[i]['price'] = product_price
        print(prices.text)
        
    return list_products, list_products_href



def main():
    driver: WebDriver = initialize_drive()
    
    try:
        list_beauties, list_beauties_href = close_popup_and_get_beauties(driver)

        # print(f"Berhasil mendapatkan {len(list_beauties)} beauties")
        # print(f"Link yang didapatkan {len(list_beauties_href)}")

        # if list_beauties and list_beauties_href:
        #     print(f"Contoh -> Kecantikan: {list_beauties[0]}, Link: {list_beauties_href[0]}\n")
        # else:
        #     print("Variabel beauties tidak memiliki isi")

        list_categories, list_categories_href = get_categories(driver, list_beauties_href , target_index=1)
        
        # print(f"Berhasil mendapatkan {len(list_categories)} categories")
        # print(f"Link yang didapatkan {len(list_categories_href)}")

        # if list_categories and list_categories_href:
        #     print(f"Contoh -> Kategori: {list_categories[-1]}, Link: {list_categories_href[-1]} \n")
        # else:
        #     print("Variabel categories tidak memiliki isi")

        list_products, list_products_href = get_products(driver, list_categories_href)
        # print(f"Berhasil mendapatkan {len(list_products)} products")
        # if list_products:
        #     print(f"Contoh -> Produk: {list_products[0]}, Link: {list_products_href[0]}")
        # else:
        #     print("Variabel products tidak memiliki isi")



    finally:
        print("\nMenutup browser...")
        driver.quit()

if __name__ == "__main__":
    main()
    