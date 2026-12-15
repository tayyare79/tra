# Şive paketi taslağı

> This is a draft format for local speech, not a working game feature. The İzmir example contains text only. Recordings require explicit permission and an open license.

Paket tek bir bölgeye ait konuşma örneklerini ve oyun içindeki kullanım yerini tarif eder. Bir şehrin tamamının aynı biçimde konuştuğunu varsayma. Bölgeyi tanıyan bir kişi metni bağlamıyla birlikte dinleyip okuyabilmeli.

## Önerilen dizin

```text
siveler/
  izmir/
    paket.json
    LISANSLAR.md
    ses/
```

Sesler varsa `ses/` altında tutulur. Oyun şimdilik paket okumuyor. Aşağıdaki JSON Schema 2020-12 taslağına göre her satırda metin zorunlu. Kayıt yoksa ses ve lisans boş, izin kapalı kalır.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": ["surum", "bolge", "satirlar"],
  "properties": {
    "surum": {"const": 1},
    "bolge": {"type": "string", "minLength": 1},
    "satirlar": {
      "type": "array", "minItems": 1,
      "items": {
        "type": "object", "additionalProperties": false,
        "required": ["cumle", "durum", "ses", "kayitIzni", "lisans"],
        "properties": {
          "cumle": {"type": "string", "minLength": 1},
          "durum": {"enum": ["kacis", "carpma", "sohbet"]},
          "ses": {"type": ["string", "null"]},
          "kayitIzni": {"type": "boolean"},
          "lisans": {"type": ["string", "null"]}
        },
        "if": {"properties": {"ses": {"type": "string"}}},
        "then": {"properties": {
          "ses": {"pattern": "^ses/[a-z0-9_-]+[.]ogg$"},
          "kayitIzni": {"const": true},
          "lisans": {"enum": ["CC0-1.0", "CC-BY-4.0"]}
        }},
        "else": {"properties": {
          "kayitIzni": {"const": false}, "lisans": {"const": null}
        }}
      }
    }
  }
}
```

## İzmir için iki satır

```json
{
  "surum": 1,
  "bolge": "İzmir",
  "satirlar": [
    {"cumle": "Napıyosun ya!", "durum": "carpma", "ses": null, "kayitIzni": false, "lisans": null},
    {"cumle": "Yavaş gari!", "durum": "kacis", "ses": null, "kayitIzni": false, "lisans": null}
  ]
}
```

## Katkı ve izin

Metnin yazarını, kaynağını ve lisansını paket künyesine yaz. Kayıt varsa dosya adını, konuşanın seçtiği atıf adını, kaynak ve lisans bağlantısını da ekle. Konuşan kişi sesinin oyunda kullanımını, düzenlenmesini ve açık lisansla yeniden dağıtımını açıkça kabul etmeli. İzin alanı tek başına kanıt sayılmaz. Bakımcı izni kontrol eder, kişisel belgeler ve iletişim bilgileri depoya girmez.

Kaydı anlaşılır ses düzeyinde ve arka plan müziği olmadan hazırla. Metin sesle aynı olmalı. Okuyucu, dosya eksikse veya izin yoksa sesi atlayıp altyazıyı korumalı. Bir olayın üst üste aynı tepkiyi üretmesini sınırla. Aşağılayıcı taklit ve izinsiz ses kopyası kabul edilmez.
