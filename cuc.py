import requests
from bs4 import BeautifulSoup
import time, random
from urllib.parse import urljoin

SITES = [
    "https://www.google.com/search?q=news+today",
    "https://www.youtube.com",
    "https://www.rbc.ru",
    "https://www.rambler.ru",
    "https://www.ozon.ru",
    "https://www.avito.ru",
    "https://www.mvideo.ru",
    "https://edition.cnn.com",
    "https://www.reddit.com",
    "https://www.curseforge.com",
    "https://github.com",
    "https://2ip.ru",
]

def get_progress(current_index, total_items):
    return int(((current_index + 1) / total_items) * 100)

# Функция теперь стала генератором
def warm_up():
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    
    exp = int(time.time()) + 36000
    total_sites = len(SITES)

    for i, url in enumerate(SITES):
        try:
            res = s.get(url, timeout=10)
            time.sleep(random.uniform(2, 4))

            soup = BeautifulSoup(res.text, 'html.parser')
            links = [a['href'] for a in soup.find_all('a', href=True) 
                     if a['href'].startswith('http') or a['href'].startswith('/')]
            
            if links:
                sub_link = random.choice(links)
                if sub_link.startswith('/'):
                    sub_link = urljoin(url, sub_link)
                s.get(sub_link, timeout=10)
                time.sleep(random.uniform(3, 5))
        except Exception as e: 
            print(f"  [!] Ошибка: {e}")
        
        # Ключевой момент: отдаем процент наружу
        yield get_progress(i, total_sites)

    # Запись куков
    with open("cookies.txt", "w", encoding="utf-8") as f:
        f.write("# Netscape HTTP Cookie File\n")
        for c in s.cookies:
            dot = "TRUE" if c.domain.startswith(".") else "FALSE"
            row = [c.domain, dot, c.path, "FALSE", str(exp), c.name, c.value]
            f.write("\t".join(row) + "\n")

# Пример того, как теперь запускать этот код:
if __name__ == "__main__":
    # Мы итерируемся по генератору warm_up()
    for progress in warm_up():
        print(f"Текущий прогресс выполнения: {progress}%")