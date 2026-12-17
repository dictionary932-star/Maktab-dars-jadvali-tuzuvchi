import json
import os

# Fayllarni har doim main.py turgan papkaning o'zida saqlash
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FAYL = os.path.join(BASE_DIR, "dars_jadvali.json")
TXT_FAYL = os.path.join(BASE_DIR, "dars_jadvali.txt")


class Dars:
    def __init__(self, fan: str, oqituvchi: str, xona: str):
        self.fan = fan
        self.oqituvchi = oqituvchi
        self.xona = xona

    def to_dict(self) -> dict:
        return {
            "fan": self.fan,
            "oqituvchi": self.oqituvchi,
            "xona": self.xona,
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            fan=data["fan"],
            oqituvchi=data["oqituvchi"],
            xona=data["xona"],
        )

    def __str__(self):
        return f"{self.fan} | O'qituvchi: {self.oqituvchi} | Xona: {self.xona}"


class Sinf:
    HAFTA_KUNLARI = [
        "Dushanba",
        "Seshanba",
        "Chorshanba",
        "Payshanba",
        "Juma",
        "Shanba",
    ]

    def __init__(self, nomi: str, rahbar: str):
        self.nomi = nomi.strip().upper()
        self.rahbar = rahbar.strip()
        self.jadval = {kun: [] for kun in self.HAFTA_KUNLARI}

    def dars_qoshish(self, kun: str, dars: Dars):
        kun_nomi = kun.strip().capitalize()
        if kun_nomi not in self.jadval:
            raise ValueError(
                f"Noto'g'ri kun: '{kun}'. Mavjud kunlar: {', '.join(self.HAFTA_KUNLARI)}"
            )
        self.jadval[kun_nomi].append(dars)

    def to_dict(self) -> dict:
        return {
            "nomi": self.nomi,
            "rahbar": self.rahbar,
            "jadval": {
                kun: [dars.to_dict() for dars in darslar]
                for kun, darslar in self.jadval.items()
            },
        }

    @classmethod
    def from_dict(cls, data: dict):
        sinf = cls(data["nomi"], data["rahbar"])
        for kun, darslar_royxati in data.get("jadval", {}).items():
            if kun in sinf.jadval:
                sinf.jadval[kun] = [Dars.from_dict(d) for d in darslar_royxati]
        return sinf

    def jadval_matni(self) -> str:
        chiziq = "=" * 55
        qatorlar = [
            chiziq,
            f"SINF: {self.nomi} | Sinf rahbari: {self.rahbar}",
            chiziq,
        ]
        for kun, darslar in self.jadval.items():
            qatorlar.append(f"\n[{kun.upper()}]")
            if not darslar:
                qatorlar.append("  Darslar kiritilmagan.")
            else:
                for indeks, dars in enumerate(darslar, start=1):
                    qatorlar.append(f"  {indeks}-soat. {dars}")
        qatorlar.append("\n" + chiziq)
        return "\n".join(qatorlar)

    def jadvalni_chiqarish(self):
        print(self.jadval_matni())


class MaktabJadvali:
    def __init__(self, json_fayl: str = JSON_FAYL, txt_fayl: str = TXT_FAYL):
        self.sinflar = {}
        self.json_fayl = json_fayl
        self.txt_fayl = txt_fayl
        self.jsondan_yuklash()

    def fayllarga_saqlash(self):
        # 1. JSON faylga saqlash
        malumotlar = {nomi: sinf.to_dict() for nomi, sinf in self.sinflar.items()}
        with open(self.json_fayl, "w", encoding="utf-8") as fayl:
            json.dump(malumotlar, fayl, ensure_ascii=False, indent=4)

        # 2. TXT faylga ham darhol yozish
        with open(self.txt_fayl, "w", encoding="utf-8") as fayl:
            fayl.write("MAKTAB DARS JADVALI\n\n")
            for sinf in self.sinflar.values():
                fayl.write(sinf.jadval_matni() + "\n\n")

    def jsondan_yuklash(self):
        if not os.path.exists(self.json_fayl):
            return
        try:
            with open(self.json_fayl, "r", encoding="utf-8") as fayl:
                malumotlar = json.load(fayl)
            self.sinflar = {
                nomi: Sinf.from_dict(sinf_data)
                for nomi, sinf_data in malumotlar.items()
            }
            print(f"JSON fayldan {len(self.sinflar)} ta sinf yuklandi.")
        except (json.JSONDecodeError, KeyError):
            print("JSON faylni o'qishda xatolik, yangidan boshlanadi.")

    def sinf_qoshish(self, nomi: str, rahbar: str):
        kalit = nomi.strip().upper()
        if not kalit:
            print("Xatolik: Sinf nomi bo'sh bo'lishi mumkin emas.")
            return
        if kalit in self.sinflar:
            print(f"'{kalit}' sinfi allaqachon mavjud.")
            return
        self.sinflar[kalit] = Sinf(kalit, rahbar)
        self.fayllarga_saqlash()
        print(f"'{kalit}' sinfi qo'shildi!")
        print(f"Saqlandi -> {self.json_fayl}")

    def dars_qoshish(self, sinf_nomi: str, kun: str, fan: str, oqituvchi: str, xona: str):
        kalit = sinf_nomi.strip().upper()
        if kalit not in self.sinflar:
            print(f"Xatolik: '{kalit}' sinfi topilmadi. Avval sinfni qo'shing.")
            return
        try:
            yangi_dars = Dars(fan.strip(), oqituvchi.strip(), xona.strip())
            self.sinflar[kalit].dars_qoshish(kun, yangi_dars)
            self.fayllarga_saqlash()
            print(f"{kalit} ({kun.strip().capitalize()}) -> '{fan}' darsi qo'shildi!")
            print(f"Saqlandi -> {self.json_fayl}")
        except ValueError as e:
            print(f"Xatolik: {e}")

    def sinf_jadvalini_chiqarish(self, sinf_nomi: str):
        kalit = sinf_nomi.strip().upper()
        if kalit not in self.sinflar:
            print(f"Xatolik: '{kalit}' sinfi topilmadi.")
            return
        self.sinflar[kalit].jadvalni_chiqarish()

    def barcha_jadvallarni_chiqarish(self):
        if not self.sinflar:
            print("Hozircha hech qanday sinf kiritilmagan.")
            return
        for sinf in self.sinflar.values():
            sinf.jadvalni_chiqarish()

    def txtdan_oqish(self):
        if not os.path.exists(self.txt_fayl):
            print("TXT fayl hali yaratilmagan.")
            return
        with open(self.txt_fayl, "r", encoding="utf-8") as fayl:
            print("\n--- TXT FAYLDAN O'QILGAN JADVAL ---")
            print(fayl.read())


def main():
    tizim = MaktabJadvali()
    print(f"JSON manzili: {tizim.json_fayl}")
    print(f"TXT manzili : {tizim.txt_fayl}")

    while True:
        print("\n--- MAKTAB DARS JADVALI TUZUVCHI ---")
        print("1. Yangi sinf qo'shish")
        print("2. Sinfga dars qo'shish")
        print("3. Bitta sinf jadvalini ko'rish")
        print("4. Barcha sinflar jadvalini ko'rish")
        print("5. TXT fayldan jadvalni o'qish")
        print("0. Chiqish")

        tanlov = input("Bo'limni tanlang (0-5): ").strip()

        if tanlov == "1":
            nomi = input("Sinf nomi (masalan, 9-A): ")
            rahbar = input("Sinf rahbari F.I.Sh.: ")
            tizim.sinf_qoshish(nomi, rahbar)

        elif tanlov == "2":
            sinf_nomi = input("Qaysi sinfga (masalan, 9-A): ")
            kun = input("Hafta kuni (Dushanba - Shanba): ")
            fan = input("Fan nomi: ")
            oqituvchi = input("O'qituvchi ismi: ")
            xona = input("Xona raqami: ")
            tizim.dars_qoshish(sinf_nomi, kun, fan, oqituvchi, xona)

        elif tanlov == "3":
            sinf_nomi = input("Sinf nomini kiriting: ")
            tizim.sinf_jadvalini_chiqarish(sinf_nomi)

        elif tanlov == "4":
            tizim.barcha_jadvallarni_chiqarish()

        elif tanlov == "5":
            tizim.txtdan_oqish()

        elif tanlov == "0":
            tizim.fayllarga_saqlash()
            print("Ma'lumotlar saqlandi. Dastur yakunlandi.")
            break
        else:
            print("Noto'g'ri tanlov! 0 dan 5 gacha raqam kiriting.")


if __name__ == "__main__":
    main()
