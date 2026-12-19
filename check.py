import os
import requests
from bs4 import BeautifulSoup

URL = "https://testcisia.it/calendario.php?tolc=cents&l=gb&lingua=inglese"
TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

def send_telegram(message):
    api_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(api_url, data={"chat_id": CHAT_ID, "text": message}, timeout=10)

def check_seats():
    response = requests.get(URL, headers=HEADERS, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    found = []
    for row in soup.find_all("tr"):
        cols = [col.get_text(" ", strip=True) for col in row.find_all("td")]
        if not cols:
            continue

        row_text = " | ".join(cols)
        row_upper = row_text.upper()

        is_cent_uni = "CENT@UNI" in row_upper
        is_available = (
            "SEATS AVAILABLE" in row_upper
            or "POSTI DISPONIBILI" in row_upper
        ) and "NO SEATS" not in row_upper

        if is_cent_uni and is_available:
            found.append(row_text)

    if found:
        msg = (
            "KONTENJAN AÇILDI!\n\n"
            + "\n---\n".join(found)
            + "\n\nKayıt: https://testcisia.it/studenti_tolc/login_studente.php"
        )
        send_telegram(msg)
        print("Kontenjan bulundu ve bildirim gönderildi.")
    else:
        print("Şu an uygun CENT@UNI kontenjanı yok.")

if __name__ == "__main__":
    send_telegram("Test mesajı: Bot sorunsuz çalışıyor!")
    check_seats()
