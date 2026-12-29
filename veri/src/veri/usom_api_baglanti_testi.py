"""Resmi Siber Güvenlik Başkanlığı API bağlantı testi.

Bu test yalnızca API'den ilk 5 kaydı okur.
Projedeki CSV dosyalarına yazmaz veya mevcut verileri değiştirmez.
"""
import json
import requests

API_URL = "https://siberguvenlik.gov.tr/api/address/index"
PARAMS = {
    "type": "domain",
    "page": 1,
    "per-page": 5,
}
HEADERS = {
    "User-Agent": "quishing-bitirme-projesi/1.1 (academic research)",
    "Accept": "application/json",
}

def main():
    print("Resmi tehdit istihbaratı API bağlantısı kontrol ediliyor...")
    try:
        response = requests.get(
            API_URL,
            params=PARAMS,
            headers=HEADERS,
            timeout=(15, 45),
        )
        print("HTTP durum kodu:", response.status_code)
        response.raise_for_status()

        data = response.json()
        print("Yanıtın üst seviye alanları:", list(data.keys()))
        print("Toplam kayıt:", data.get("totalCount", "Yanıtta yok"))
        print("Bu yanıttaki kayıt sayısı:", data.get("count", "Yanıtta yok"))

        records = data.get("models", [])
        if not isinstance(records, list):
            raise ValueError("'models' alanı liste biçiminde değil.")

        print("\nİlk kayıt örneği:")
        if records:
            print(json.dumps(records[0], ensure_ascii=False, indent=2))
        else:
            print("API bu sorguda kayıt döndürmedi.")

        print("\nTEST SONUCU: API yanıt verdi.")
        print("Hiçbir proje dosyası değiştirilmedi.")
    except requests.RequestException as exc:
        print("\nAPI bağlantı hatası:", exc)
        print("Hiçbir proje dosyası değiştirilmedi.")
        raise SystemExit(1)
    except (ValueError, json.JSONDecodeError) as exc:
        print("\nAPI yanıtı beklenen JSON yapısında değil:", exc)
        print("Hiçbir proje dosyası değiştirilmedi.")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
